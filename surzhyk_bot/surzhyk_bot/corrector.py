import re
from dataclasses import dataclass, field

try:
    import pymorphy3
    _morph = pymorphy3.MorphAnalyzer(lang='uk')
    MORPH_AVAILABLE = True
except Exception:
    _morph = None
    MORPH_AVAILABLE = False


def _inflect_like(norm_lemma: str, original_word: str) -> str:
    """
    Намагається поставити norm_lemma у ту саму граматичну форму,
    що й original_word. Якщо pymorphy3 недоступний або не вдалося —
    повертає norm_lemma як є.
    """
    if not MORPH_AVAILABLE:
        return norm_lemma

    # Отримуємо граматичні теги оригінального слова
    orig_parsed = _morph.parse(original_word.lower())
    if not orig_parsed:
        return norm_lemma
    orig_tag = orig_parsed[0].tag

    # Граматичні категорії, які хочемо перенести
    grammemes_to_copy = set()
    for grammeme in orig_tag.grammemes:
        grammemes_to_copy.add(grammeme)

    # Парсимо нормативну лему
    norm_parsed = _morph.parse(norm_lemma.lower())
    if not norm_parsed:
        return norm_lemma

    norm_parse = norm_parsed[0]

    # Пробуємо проінфлектувати
    try:
        inflected = norm_parse.inflect(grammemes_to_copy)
        if inflected:
            return inflected.word
    except Exception:
        pass

    # Якщо не вдалося — пробуємо тільки базові категорії
    basic = set()
    pos = orig_tag.POS
    if pos in ('VERB', 'INFN'):
        for g in ('tense', 'person', 'number', 'gender', 'mood'):
            val = getattr(orig_tag, g, None)
            if val:
                basic.add(val)
    elif pos in ('NOUN', 'ADJF', 'PRTF'):
        for g in ('case', 'number', 'gender'):
            val = getattr(orig_tag, g, None)
            if val:
                basic.add(val)

    if basic:
        try:
            inflected = norm_parse.inflect(basic)
            if inflected:
                return inflected.word
        except Exception:
            pass

    return norm_lemma


@dataclass
class Replacement:
    original:    str
    corrected:   str
    explanation: str
    position:    int
    match_type:  str   # "exact" | "syntax"


class SurzhykCorrector:
    def __init__(self, db_manager):
        self.db = db_manager
        # Завантажуємо патерни з БД, а не захардкоджені
        self._syntax_patterns = self.db.get_syntax_patterns()

    # ── Головний метод ────────────────────────────────────────────────────
    def correct(self, text: str) -> dict:
        replacements = []

        # Спочатку синтаксис (фрази), потім лексика (окремі слова)
        corrected_text, syn_reps = self._apply_syntax_patterns(text)
        replacements.extend(syn_reps)

        corrected_text, lex_reps = self._correct_lexical(corrected_text)
        replacements.extend(lex_reps)

        return {
            "original":     text,
            "corrected":    corrected_text,
            "replacements": replacements,
        }

    # ── Синтаксична корекція ──────────────────────────────────────────────
    def _apply_syntax_patterns(self, text: str):
        replacements = []
        for pattern, replacement, explanation in self._syntax_patterns:
            try:
                matches = list(re.finditer(pattern, text, flags=re.IGNORECASE | re.UNICODE))
            except re.error:
                continue
            for m in reversed(matches):
                original_fragment = m.group(0)
                repl = _match_case(original_fragment, replacement)
                replacements.append({
                    "original":    original_fragment,
                    "corrected":   repl,
                    "explanation": explanation,
                    "position":    m.start(),
                    "match_type":  "syntax",
                })
                text = text[:m.start()] + repl + text[m.end():]
        return text, replacements

    # ── Лексична корекція ─────────────────────────────────────────────────
    def _correct_lexical(self, text: str):
        tokens       = _tokenize(text)
        result       = []
        replacements = []

        for token in tokens:
            if not token["is_word"]:
                result.append(token["value"])
                continue

            word = token["value"]
            repl = None

            # 1. Точний пошук за словоформою (швидко)
            row = self.db.lookup_raw(word.lower())

            # 2. Через лематизацію pymorphy3
            if not row:
                row = self.db.lookup_exact(word)

            # 3. Резервний пошук: усічення типових закінчень
            #    (для русизмів, де pymorphy3 дає неправильну лему)
            if not row:
                row = self.db.lookup_suffix_fallback(word.lower())

            if row:
                # Відтворюємо правильну словоформу, а не просто інфінітив
                norm_form = _inflect_like(row["norm_lemma"], word)
                corrected_word = _match_case(word, norm_form)
                # Пропускаємо якщо лема == норма (нормативне слово)
                if corrected_word.lower() != word.lower():
                    repl = {
                        "original":    word,
                        "corrected":   corrected_word,
                        "explanation": row["explanation"],
                        "position":    token["pos"],
                        "match_type":  "exact",
                    }

            if repl:
                replacements.append(repl)
                result.append(repl["corrected"])
            else:
                result.append(word)

        return "".join(result), replacements


# ── Допоміжні функції ─────────────────────────────────────────────────────

def _tokenize(text: str) -> list:
    """
    Розбиває текст на токени.
    Слово — суцільна послідовність українських літер та апострофів.
    Дефіс НЕ входить у слово, щоб 'будь-який' розбивалось на два токени
    і кожне з них перевірялось окремо.
    Числа та латиниця йдуть як не-слова — не чіпаємо їх.
    """
    pattern = re.compile(
        r"([А-ЯҐЄІЇа-яґєіїʼ'\u2019]+|[^А-ЯҐЄІЇа-яґєіїʼ'\u2019]+)",
        re.UNICODE,
    )
    tokens = []
    for m in pattern.finditer(text):
        val = m.group(0)
        tokens.append({
            "value":   val,
            "is_word": bool(re.match(r"[А-ЯҐЄІЇа-яґєіїʼ\u2019]+", val, re.UNICODE)),
            "pos":     m.start(),
        })
    return tokens


def _match_case(original: str, replacement: str) -> str:
    """Зберігає регістр першої літери оригіналу."""
    if not original or not replacement:
        return replacement
    if original.isupper():
        return replacement.upper()
    if original[0].isupper():
        return replacement[0].upper() + replacement[1:]
    return replacement
