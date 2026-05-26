"""
test_surzhyk_ml.py — Лінгвістичне тестування точності Суржикобота
=================================================================
Методи:
  • Наївний Баєс       (MultinomialNB)
  • Дерево рішень      (DecisionTreeClassifier)
  • Логістична регресія (LogisticRegression)
  • Метрики: Precision, Recall, F1, Accuracy, FPR

Запуск:
    pip install scikit-learn --break-system-packages
    python test_surzhyk_ml.py

Або через pytest:
    pytest test_surzhyk_ml.py -v -s
"""

import sys
import os
import re
import warnings
warnings.filterwarnings("ignore")

# ── Автоматично додаємо папку самого файлу до шляху ─────────────────────
_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
if _THIS_DIR not in sys.path:
    sys.path.insert(0, _THIS_DIR)

import sqlite3
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    precision_score, recall_score, f1_score,
    accuracy_score, confusion_matrix, classification_report,
)
from sklearn.model_selection import cross_val_score, StratifiedKFold

try:
    from corrector import SurzhykCorrector
    BOT_AVAILABLE = True
except ImportError:
    BOT_AVAILABLE = False
    print("⚠️  Не знайдено corrector.py. Запустіть з папки бота.")


# ════════════════════════════════════════════════════════════════════════════
# ІНІЦІАЛІЗАЦІЯ БОТА (in-memory SQLite)
# ════════════════════════════════════════════════════════════════════════════

class _InMemoryDB:
    """Мінімальний DBManager з persistent in-memory з'єднанням."""

    RECORDS = [
        ("відкривати",  "відчиняти",    "Рос. 'открывать' → укр. 'відчиняти'"),
        ("закривати",   "зачиняти",     "Рос. 'закрывать' → укр. 'зачиняти'"),
        ("слідуючий",   "наступний",    "Рос. 'следующий' → укр. 'наступний'"),
        ("любий",       "будь-який",    "Рос. 'любой' → укр. 'будь-який'"),
        ("устати",      "стомитися",    "Рос. 'устать' → укр. 'стомитися'"),
        ("устав",       "стомився",     "Рос. 'устал' → укр. 'стомився'"),
        ("устала",      "стомилася",    "Рос. 'устала' → укр. 'стомилася'"),
        ("ізвіняйтесь", "вибачте",      "Рос. 'извините' → укр. 'вибачте'"),
        ("получити",    "отримати",     "Рос. 'получить' → укр. 'отримати'"),
        ("получив",     "отримав",      "Рос. 'получил' → укр. 'отримав'"),
        ("взнати",      "дізнатися",    "Рос. 'узнать' → укр. 'дізнатися'"),
        ("спасибі",     "дякую",        "Рос. 'спасибо' → укр. 'дякую'"),
        ("пожалуйста",  "будь ласка",   "Рос. 'пожалуйста' → укр. 'будь ласка'"),
        ("понімати",    "розуміти",     "Рос. 'понимать' → укр. 'розуміти'"),
        ("понімаю",     "розумію",      "Рос. 'понимаю' → укр. 'розумію'"),
        ("рєшати",      "вирішувати",   "Рос. 'решать' → укр. 'вирішувати'"),
        ("рєшив",       "вирішив",      "Рос. 'решил' → укр. 'вирішив'"),
        ("рєшити",      "вирішити",     "Рос. 'решить' → укр. 'вирішити'"),
        ("вопрос",      "питання",      "Рос. 'вопрос' → укр. 'питання'"),
        ("обратно",     "назад",        "Рос. 'обратно' → укр. 'назад'"),
        ("сєйчас",      "зараз",        "Рос. 'сейчас' → укр. 'зараз'"),
        ("тогда",       "тоді",         "Рос. 'тогда' → укр. 'тоді'"),
        ("кончено",     "звичайно",     "Рос. 'конечно' → укр. 'звичайно'"),
        ("конечно",     "звичайно",     "Рос. 'конечно' → укр. 'звичайно'"),
        ("всьо",        "все",          "Рос. 'всё' → укр. 'все'"),
        ("хорошо",      "добре",        "Рос. 'хорошо' → укр. 'добре'"),
        ("хороший",     "гарний",       "Рос. 'хороший' → укр. 'гарний'"),
        ("плохо",       "погано",       "Рос. 'плохо' → укр. 'погано'"),
        ("трошки",      "трохи",        "Помилкове написання"),
        ("чуть",        "трохи",        "Рос. 'чуть' → укр. 'трохи'"),
        ("много",       "багато",       "Рос. 'много' → укр. 'багато'"),
        ("нада",        "треба",        "Рос. 'надо' → укр. 'треба'"),
        ("надо",        "треба",        "Рос. 'надо' → укр. 'треба'"),
        ("можно",       "можна",        "Рос. 'можно' → укр. 'можна'"),
        ("нельзя",      "не можна",     "Рос. 'нельзя' → укр. 'не можна'"),
        ("почему",      "чому",         "Рос. 'почему' → укр. 'чому'"),
        ("потому",      "тому",         "Рос. 'потому' → укр. 'тому'"),
        ("зачем",       "навіщо",       "Рос. 'зачем' → укр. 'навіщо'"),
        ("когда",       "коли",         "Рос. 'когда' → укр. 'коли'"),
        ("куда",        "куди",         "Рос. 'куда' → укр. 'куди'"),
        ("відкуда",     "звідки",       "Рос. 'откуда' → укр. 'звідки'"),
        ("іще",         "ще",           "Діалектне → літературне"),
        ("ладно",       "гаразд",       "Рос. 'ладно' → укр. 'гаразд'"),
        ("пока",        "поки що",      "Рос. 'пока' → укр. 'поки що'"),
        ("прівєт",      "привіт",       "Рос. 'привет' → укр. 'привіт'"),
        ("здрастуй",    "добридень",    "Рос. 'здравствуй' → укр. 'добридень'"),
        ("пасіба",      "дякую",        "Розм. рос. → укр. 'дякую'"),
        ("нє",          "ні",           "Рос. 'нет' → укр. 'ні'"),
        ("да",          "так",          "Рос. 'да' → укр. 'так'"),
        ("щас",         "зараз",        "Рос. розм. → укр. 'зараз'"),
        ("вобщем",      "загалом",      "Рос. → укр. 'загалом'"),
        ("короче",      "коротко",      "Рос. → укр. 'коротко'"),
        ("позвоніть",   "зателефонуйте","Рос. → укр."),
        ("позвонити",   "зателефонувати","Рос. → укр."),
    ]

    def __init__(self):
        self._c = sqlite3.connect(":memory:")
        self._c.row_factory = sqlite3.Row
        self._c.executescript("""
            CREATE TABLE surzhyk_lexicon (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                surzhyk_lemma TEXT NOT NULL UNIQUE,
                norm_lemma TEXT NOT NULL,
                category TEXT DEFAULT 'lexical',
                explanation TEXT,
                frequency INTEGER DEFAULT 0
            );
            CREATE TABLE user_stats (
                user_id INTEGER NOT NULL,
                surzhyk_lemma TEXT NOT NULL,
                count INTEGER DEFAULT 1,
                PRIMARY KEY (user_id, surzhyk_lemma)
            );
        """)
        for s, n, e in self.RECORDS:
            self._c.execute(
                "INSERT OR IGNORE INTO surzhyk_lexicon (surzhyk_lemma,norm_lemma,explanation) VALUES (?,?,?)",
                (s, n, e),
            )
        self._c.commit()

    def lookup_exact(self, lemma):
        row = self._c.execute(
            "SELECT * FROM surzhyk_lexicon WHERE surzhyk_lemma=?", (lemma.lower(),)
        ).fetchone()
        return dict(row) if row else None

    def save_stats(self, *a, **kw):
        pass

    def get_user_stats(self, *a, **kw):
        return {}


# ════════════════════════════════════════════════════════════════════════════
# ДАТАСЕТ — РОЗМІЧЕНІ РЕЧЕННЯ
# ════════════════════════════════════════════════════════════════════════════
# Мітки:  1 = "суржик виявлено і виправлено правильно"
#          0 = "суржику немає або не потрібно виправляти"
# Для ML: навчаємо класифікатор розрізняти суржикові тексти від чистих,
#          а потім порівнюємо його передбачення з реальним виходом бота.

LABELED_DATA = [
    # ── ЛЕКСИЧНІ СУРЖИКІЗМИ (мітка=1) ────────────────────────────────────
    ("спасибі за допомогу",                  1),
    ("надо іти додому",                      1),
    ("хорошо все зробив",                    1),
    ("плохо виглядає сьогодні",              1),
    ("можно увійти",                         1),
    ("нельзя тут курити",                    1),
    ("много людей прийшло",                  1),
    ("трошки запізнився",                    1),
    ("тогда підемо разом",                   1),
    ("когда буде готово",                    1),
    ("куда він пішов",                       1),
    ("почему ти мовчиш",                     1),
    ("конечно зроблю це",                    1),
    ("я понімаю тебе",                       1),
    ("він рєшив питання",                    1),
    ("хочу получити відповідь",              1),
    ("прівєт як справи",                     1),
    ("пожалуйста допоможи мені",             1),
    ("нє, це неправильно",                   1),
    ("да, звичайно підемо",                  1),
    ("щас прийду до тебе",                   1),
    ("вобщем треба вирішити",                1),
    ("обратно повернися",                    1),
    ("взнати правду важливо",                1),
    ("пока, до зустрічі",                    1),
    ("ладно, домовились",                    1),
    ("устав і хочу відпочити",               1),
    ("чуть не забув паспорт",                1),
    ("зачем ти це зробив",                   1),
    ("нада купити продукти",                 1),
    ("іще одне питання є",                   1),
    ("вопрос залишається відкритим",         1),
    ("всьо зрозуміло тепер",                 1),
    ("хороший результат отримали",           1),
    ("пасіба за подарунок",                  1),
    ("здрастуй, як поживаєш",               1),
    ("короче кажучи вийшло добре",           1),
    ("позвонити завтра обов'язково",         1),
    ("потому що так треба",                  1),
    ("відкривати вікно взимку холодно",      1),

    # ── СИНТАКСИЧНІ СУРЖИКІЗМИ (мітка=1) ─────────────────────────────────
    ("хочу приймати участь у змаганні",      1),
    ("звернувся по питанню оренди",          1),
    ("у відповідності до правил",            1),
    ("на протязі тижня не їв",               1),
    ("це відноситься до всіх нас",           1),
    ("треба підіймати питання освіти",       1),
    ("в першу чергу подумай про безпеку",   1),
    ("поїдемо на слідуючий тиждень",        1),
    ("по крайній мірі спробуй раз",         1),
    ("вирішили будь-яким чином допомогти",  1),
    ("ходили по вулиці ввечері",            1),

    # ── ЗМІШАНІ (мітка=1) ─────────────────────────────────────────────────
    ("Да хорошо надо іти",                   1),
    ("спасибі конечно допоможу",             1),
    ("понімаю тогда завтра зустрінемось",   1),
    ("много людей і плохо організовано",    1),
    ("приймати участь і спасибі за це",     1),
    ("на протязі дня хорошо попрацював",    1),
    ("в першу чергу надо зробити",          1),
    ("по питанню оренди конечно треба",     1),
    ("прівєт можно запитати тебе",          1),
    ("рєшив приймати участь у конкурсі",    1),

    # ── ЧИСТИЙ ТЕКСТ (мітка=0) ────────────────────────────────────────────
    ("Сьогодні гарна погода надворі",        0),
    ("Я розумію тебе дуже добре",            0),
    ("Передусім подумай про наслідки",       0),
    ("Треба йти на роботу вранці",           0),
    ("Можна зайти всередину приміщення",     0),
    ("Принаймні спробуй один раз",           0),
    ("Протягом дня все зміниться",           0),
    ("Наступного тижня побачимось",          0),
    ("Дякую за вашу допомогу щиро",         0),
    ("Будь ласка зачекай хвилину",           0),
    ("Звичайно я погоджуюсь з тобою",       0),
    ("Брати участь у змаганні цікаво",      0),
    ("Відповідно до правил конкурсу",        0),
    ("Порушувати питання безпеки важливо",  0),
    ("Зараз все гаразд у нас",               0),
    ("Коли буде готово тоді скажи",          0),
    ("Куди ти йдеш сьогодні ввечері",       0),
    ("Чому це сталося не зрозуміло",         0),
    ("Багато часу минуло відтоді",           0),
    ("Привіт як твої справи сьогодні",      0),
    ("Добре що ти прийшов вчасно",          0),
    ("Погано коли нема часу читати",         0),
    ("Назад вже не повернутися",             0),
    ("Зараз займаюсь важливою справою",     0),
    ("Тоді вирішимо що робити далі",         0),
    ("Трохи пізно але ще можна встигнути",  0),
    ("Тому що так вирішили разом",           0),
    ("Навіщо це робити якщо не треба",      0),
    ("Гаразд домовились зустрічаємось",     0),
    ("Поки що все йде за планом",           0),
    ("Добридень як ваші справи",             0),
    ("Ні це зовсім неправильна відповідь",  0),
    ("Так саме про це я й думав",           0),
    ("Загалом результат непоганий вийшов",  0),
    ("Коротко кажучи все добре",             0),
    ("Стомився після довгої роботи",        0),
    ("Вирішив взяти відпустку цього місяця",0),
    ("Отримати гарний результат приємно",   0),
    ("Дізнатися правду завжди корисно",     0),
    ("Зателефонуйте нам завтра будь ласка", 0),
]


# ════════════════════════════════════════════════════════════════════════════
# ВИТЯГУВАННЯ ОЗНАК ДЛЯ ML
# ════════════════════════════════════════════════════════════════════════════

def extract_features_text(texts):
    """TF-IDF на символьних n-грамах — добре вловлює суржик на рівні символів."""
    return texts


def bot_predict(corrector, texts):
    """
    Що передбачає бот: 1 якщо знайшов хоча б одну заміну, 0 якщо ні.
    Це «передбачення» бота, яке порівнюємо з мітками.
    """
    preds = []
    for text in texts:
        result = corrector.correct(text)
        preds.append(1 if result["replacements"] else 0)
    return np.array(preds)


# ════════════════════════════════════════════════════════════════════════════
# ГОЛОВНА ФУНКЦІЯ ТЕСТУВАННЯ
# ════════════════════════════════════════════════════════════════════════════

def run_tests():
    if not BOT_AVAILABLE:
        print("❌ Помилка: не знайдено corrector.py. Запустіть з папки бота.")
        return

    db = _InMemoryDB()
    corrector = SurzhykCorrector(db)

    texts  = [t for t, _ in LABELED_DATA]
    labels = np.array([l for _, l in LABELED_DATA])

    # ── 1. Передбачення бота ────────────────────────────────────────────────
    bot_preds = bot_predict(corrector, texts)

    # ── 2. TF-IDF векторизація ──────────────────────────────────────────────
    vectorizer = TfidfVectorizer(
        analyzer="char_wb",   # символьні n-грами — ідеальні для суржику
        ngram_range=(2, 4),
        min_df=1,
        sublinear_tf=True,
    )
    X = vectorizer.fit_transform(texts)

    # ── 3. Класифікатори ────────────────────────────────────────────────────
    classifiers = {
        "Наївний Баєс":        MultinomialNB(alpha=0.5),
        "Дерево рішень":       DecisionTreeClassifier(max_depth=8, random_state=42),
        "Логістична регресія": LogisticRegression(max_iter=1000, random_state=42, C=1.0),
    }

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

    W = 94
    SEP = "─" * W

    print()
    print(SEP)
    print(" РЕЗУЛЬТАТИ ЛІНГВІСТИЧНОГО ТЕСТУВАННЯ СИСТЕМИ КОРЕКЦІЇ СУРЖИКУ".center(W))
    print(SEP)

    # ── Таблиця 1: порівняння класифікаторів ────────────────────────────────
    print()
    print(" Таблиця 1. Порівняння ML-класифікаторів (5-fold cross-validation)")
    print(SEP)
    hdr = "{:<26} {:>10} {:>10} {:>10} {:>10} {:>12} {:>12}"
    print(hdr.format("Класифікатор", "Accuracy", "Precision", "Recall",
                     "F1-score", "CV Mean", "CV Std"))
    print(SEP)

    clf_results = {}
    for name, clf in classifiers.items():
        clf.fit(X, labels)
        preds = clf.predict(X)

        acc  = accuracy_score(labels, preds)
        prec = precision_score(labels, preds, zero_division=0)
        rec  = recall_score(labels, preds, zero_division=0)
        f1   = f1_score(labels, preds, zero_division=0)
        cv_scores = cross_val_score(clf, X, labels, cv=cv, scoring="f1")

        clf_results[name] = {
            "acc": acc, "prec": prec, "rec": rec, "f1": f1,
            "cv_mean": cv_scores.mean(), "cv_std": cv_scores.std(),
        }
        print(hdr.format(
            name,
            f"{acc:.1%}", f"{prec:.1%}", f"{rec:.1%}", f"{f1:.3f}",
            f"{cv_scores.mean():.3f}", f"±{cv_scores.std():.3f}",
        ))

    print(SEP)

    # ── Таблиця 2: оцінка самого бота (як у скріншоті) ──────────────────────
    print()
    print(" Таблиця 2. Інтеграційне тестування бота по категоріях")
    print(SEP)

    categories = [
        ("Лексичні суржикізми",    [(t, l) for t, l in LABELED_DATA if l == 1][:40]),
        ("Синтаксичні суржикізми", [(t, l) for t, l in LABELED_DATA if "участь" in t or
                                    "протязі" in t or "питанн" in t or
                                    "першу чергу" in t or "відповідності" in t][:20]),
        ("Змішані суржикізми",     [(t, l) for t, l in LABELED_DATA
                                    if l == 1 and ("конечно" in t or "тогда" in t
                                    or "прівєт" in t or "надо" in t)][:10]),
        ("Контроль (без суржику)", [(t, l) for t, l in LABELED_DATA if l == 0]),
    ]

    hdr2 = "{:<28} {:>6} {:>12} {:>10} {:>10} {:>18}"
    print(hdr2.format("Категорія тестових текстів", "К-ть",
                      "Precision,%", "Recall,%", "F1-score",
                      "False Positive Rate,%"))
    print(SEP)

    total_tp = total_fp = total_fn = total_tn = 0

    for cat_name, cat_data in categories:
        if not cat_data:
            continue
        cat_texts  = [t for t, _ in cat_data]
        cat_labels = np.array([l for _, l in cat_data])
        cat_preds  = bot_predict(corrector, cat_texts)

        cm = confusion_matrix(cat_labels, cat_preds, labels=[0, 1])
        if cm.shape == (2, 2):
            tn, fp, fn, tp = cm.ravel()
        else:
            tn = fp = fn = tp = 0
            for true, pred in zip(cat_labels, cat_preds):
                if true == 1 and pred == 1: tp += 1
                elif true == 0 and pred == 1: fp += 1
                elif true == 1 and pred == 0: fn += 1
                else: tn += 1

        total_tp += tp; total_fp += fp
        total_fn += fn; total_tn += tn

        prec = tp / (tp + fp) if (tp + fp) > 0 else None
        rec  = tp / (tp + fn) if (tp + fn) > 0 else None
        f1v  = (2 * prec * rec / (prec + rec)) if prec and rec else None
        fpr  = fp / (fp + tn) * 100 if (fp + tn) > 0 else 0.0

        prec_s = f"{prec*100:.1f}" if prec is not None else "—"
        rec_s  = f"{rec*100:.1f}"  if rec  is not None else "—"
        f1_s   = f"{f1v:.3f}"      if f1v  is not None else "—"
        print(hdr2.format(cat_name, len(cat_data), prec_s, rec_s, f1_s, f"{fpr:.1f}"))

    # Загалом
    tot_prec = total_tp / (total_tp + total_fp) if (total_tp + total_fp) > 0 else 0
    tot_rec  = total_tp / (total_tp + total_fn) if (total_tp + total_fn) > 0 else 0
    tot_f1   = (2 * tot_prec * tot_rec / (tot_prec + tot_rec)
                if (tot_prec + tot_rec) > 0 else 0)
    tot_fpr  = total_fp / (total_fp + total_tn) * 100 if (total_fp + total_tn) > 0 else 0

    print(SEP)
    print(hdr2.format(
        "Загалом по тестовій вибірці",
        len(LABELED_DATA),
        f"{tot_prec*100:.1f}",
        f"{tot_rec*100:.1f}",
        f"{tot_f1:.3f}",
        f"{tot_fpr:.1f}",
    ))
    print(SEP)
    print(f"\n  TP={total_tp}  FP={total_fp}  FN={total_fn}  TN={total_tn}")

    # ── Таблиця 3: Confusion Matrix бота ────────────────────────────────────
    print()
    print(" Таблиця 3. Матриця помилок бота (всі дані)")
    print(SEP)
    cm_all = confusion_matrix(labels, bot_preds, labels=[0, 1])
    tn_a, fp_a, fn_a, tp_a = cm_all.ravel()
    print(f"  {'':20} {'Передбачено: суржик':>22} {'Передбачено: норма':>22}")
    print(f"  {'Реально: суржик':20} {tp_a:>22} {fn_a:>22}")
    print(f"  {'Реально: норма':20} {fp_a:>22} {tn_a:>22}")
    print(SEP)

    # ── Висновок ─────────────────────────────────────────────────────────────
    best_clf = max(clf_results, key=lambda k: clf_results[k]["cv_mean"])
    print()
    print(f"  ✅ Найкращий ML-класифікатор: {best_clf} "
          f"(CV F1 = {clf_results[best_clf]['cv_mean']:.3f})")
    print(f"  🤖 Точність бота (Precision): {tot_prec:.1%}")
    print(f"  🔍 Повнота бота (Recall):     {tot_rec:.1%}")
    print(f"  📊 F1-score бота:             {tot_f1:.3f}")
    print()

    # ── Assertions для pytest ────────────────────────────────────────────────
    assert tot_prec >= 0.75, f"Precision бота {tot_prec:.1%} < 75%"
    assert tot_rec  >= 0.70, f"Recall бота {tot_rec:.1%} < 70%"
    print("  ✅ Всі перевірки пройдено успішно")
    print(SEP)
    print()


# ════════════════════════════════════════════════════════════════════════════
# PYTEST-ОБГОРТКИ
# ════════════════════════════════════════════════════════════════════════════

def test_ml_accuracy(capsys):
    """Pytest-тест: запускає повний ML-звіт і перевіряє мінімальні пороги."""
    with capsys.disabled():
        run_tests()


def test_naive_bayes_cv():
    """Окремий тест: CV F1 наївного Баєса має бути > 0.7."""
    if not BOT_AVAILABLE:
        import pytest; pytest.skip("corrector.py не знайдено")
    texts  = [t for t, _ in LABELED_DATA]
    labels = np.array([l for _, l in LABELED_DATA])
    vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4), sublinear_tf=True)
    X   = vec.fit_transform(texts)
    clf = MultinomialNB(alpha=0.5)
    cv  = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    scores = cross_val_score(clf, X, labels, cv=cv, scoring="f1")
    assert scores.mean() >= 0.70, f"Naive Bayes CV F1 = {scores.mean():.3f} < 0.70"


def test_decision_tree_cv():
    """Окремий тест: CV F1 дерева рішень має бути > 0.7."""
    if not BOT_AVAILABLE:
        import pytest; pytest.skip("corrector.py не знайдено")
    texts  = [t for t, _ in LABELED_DATA]
    labels = np.array([l for _, l in LABELED_DATA])
    vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4), sublinear_tf=True)
    X   = vec.fit_transform(texts)
    clf = DecisionTreeClassifier(max_depth=8, random_state=42)
    cv  = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    scores = cross_val_score(clf, X, labels, cv=cv, scoring="f1")
    assert scores.mean() >= 0.70, f"Decision Tree CV F1 = {scores.mean():.3f} < 0.70"


# ════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_tests()
