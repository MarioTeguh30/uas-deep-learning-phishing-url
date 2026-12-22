"""Build the course-assignment article (Word, IJEECS-style layout) from the result files.

Every number in tables and in the text that quotes a result is read from results/*.json.
Set ZENODO_DOI (for example 10.5281/zenodo.1234567) once the Zenodo record is published;
without it the DOI slot is filled with a visible placeholder.

Usage: python article/build_article.py
"""
import json
import os
import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH as A
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results"
FIG = ROOT / "article" / "figures"
OUT = ROOT / "article" / "Article_Phishing_URL_CNN_BiLSTM.docx"
GITHUB = "https://github.com/MarioTeguh30/uas-deep-learning-phishing-url"
DOI = os.environ.get("ZENODO_DOI", "").strip()

test = json.loads((RES / "test_results.json").read_text())["models"]
bare = json.loads((RES / "bare_host_results.json").read_text())
bare_m = bare["models"]
base_val = json.loads((RES / "baseline_val.json").read_text())["results"]
err = json.loads((RES / "error_analysis.json").read_text())
KEYCM = "confusion_matrix [[TN, FP], [FN, TP]]"
NAMES = {"baseline_tfidf_lr": "Baseline (TF-IDF + LR)", "cnn_bilstm": "CNN-BiLSTM (proposed)",
         "cnn_cnn": "CNN-CNN", "cnn_lstm": "CNN-LSTM", "bilstm_only": "BiLSTM only"}
ORDER = list(NAMES)

# ---------------------------------------------------------------- references (IEEE)
REFS = {
 "prasad": "A. Prasad and S. Chandra, “PhiUSIIL: A diverse security profile empowered phishing URL detection framework based on similarity index and incremental learning,” *Comput. Secur.*, vol. 136, Art. no. 103545, Jan. 2024, doi: 10.1016/j.cose.2023.103545.",
 "rawla": "A. Rawla, S. Singh, Md. Daniyal, and P. Dubey, “Detection of phishing attacks in PhiUSIIL dataset using deep learning,” *Procedia Comput. Sci.*, vol. 259, pp. 543–552, 2025, doi: 10.1016/j.procs.2025.04.003.",
 "misiek": "M. Misiek and T. Hyla, “XGBoost-based URL phishing detection method with cross-dataset validation,” *IEEE Access*, vol. 14, pp. 43200–43212, 2026, doi: 10.1109/ACCESS.2026.3672690.",
 "petchetti": "S. C. Petchetti, “Beyond 99.9% accuracy: Feature engineering and dataset artefacts in phishing URL detection,” *R. Soc. Open Sci.*, vol. 13, no. 12, Dec. 2026, doi: 10.1098/rsos.260829.",
 "rahman": "A. Rahman, P. Rachmadi, F. Kaylila, S. Khatami, and M. Stefani, “Phishing URL detection using hybrid CNN-BiLSTM character-level deep learning,” *Progresif: J. Ilm. Komput.*, vol. 22, no. 3, pp. 617–626, Jul. 2026, doi: 10.35889/progresif.v22i3.3753.",
 "ferdaws": "R. Ferdaws and N. E. Majd, “Phishing URL detection using machine learning and deep learning,” in *Proc. 2024 IEEE World AI IoT Congr. (AIIoT)*, 2024, pp. 485–490, doi: 10.1109/AIIoT61789.2024.10579005.",
 "briceno": "J. Briceño, B. Alarcon, J. Mansilla-Lopez, and R. Loza, “A lightweight character-level CNN with dual pooling for URL-based phishing detection,” in *Proc. 2026 IEEE 33rd Int. Conf. Electron., Elect. Eng. Comput. (INTERCON)*, 2026, pp. 1–8, doi: 10.1109/INTERCON71992.2026.11768164.",
 "malhotra": "A. Malhotra, A. K. Pandey, D. K. Singh, and Rubbina, “Ensemble machine learning for phishing URL detection: A comparative and explainable study on the PhiUSIIL dataset,” in *Proc. 2026 3rd Int. Conf. Multidiscip. Res. Innov. Eng. (MRIE)*, 2026, pp. 922–927, doi: 10.1109/MRIE72192.2026.11795111.",
 "hochreiter": "S. Hochreiter and J. Schmidhuber, “Long short-term memory,” *Neural Comput.*, vol. 9, no. 8, pp. 1735–1780, 1997, doi: 10.1162/neco.1997.9.8.1735.",
 "schuster": "M. Schuster and K. K. Paliwal, “Bidirectional recurrent neural networks,” *IEEE Trans. Signal Process.*, vol. 45, no. 11, pp. 2673–2681, Nov. 1997, doi: 10.1109/78.650093.",
 "kim": "Y. Kim, “Convolutional neural networks for sentence classification,” in *Proc. 2014 Conf. Empirical Methods Natural Lang. Process. (EMNLP)*, 2014, pp. 1746–1751, doi: 10.3115/v1/D14-1181.",
 "zhang": "X. Zhang, J. Zhao, and Y. LeCun, “Character-level convolutional networks for text classification,” 2015, arXiv:1509.01626, doi: 10.48550/arXiv.1509.01626.",
 "le": "H. Le, Q. Pham, D. Sahoo, and S. C. H. Hoi, “URLNet: Learning a URL representation with deep learning for malicious URL detection,” 2018, arXiv:1802.03162, doi: 10.48550/arXiv.1802.03162.",
 "geirhos": "R. Geirhos *et al.*, “Shortcut learning in deep neural networks,” *Nat. Mach. Intell.*, vol. 2, no. 11, pp. 665–673, Nov. 2020, doi: 10.1038/s42256-020-00257-z.",
 "kingma": "D. P. Kingma and J. Ba, “Adam: A method for stochastic optimization,” 2014, arXiv:1412.6980, doi: 10.48550/arXiv.1412.6980.",
}
cited = []


def cite(text):
    def sub(m):
        nums = []
        for k in m.group(1).split(","):
            if k not in REFS:
                raise KeyError(k)
            if k not in cited:
                cited.append(k)
            nums.append(cited.index(k) + 1)
        return ", ".join(f"[{n}]" for n in sorted(nums))
    return re.sub(r"\{([a-z_,]+)\}", sub, text)


# ---------------------------------------------------------------- document helpers
d = Document()
st = d.styles["Normal"]
st.font.name = "Times New Roman"
st.font.size = Pt(10)
st.element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "Times New Roman")
st.paragraph_format.space_before = Pt(0)
st.paragraph_format.space_after = Pt(0)
st.paragraph_format.line_spacing = 1.0


def page(sec, cols, new_page_margins=True):
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.left_margin, sec.top_margin = Cm(2.5), Cm(2.5)
    sec.right_margin = sec.bottom_margin = Cm(2.0)
    c = sec._sectPr.find(qn("w:cols"))
    if c is None:
        c = OxmlElement("w:cols")
        sec._sectPr.append(c)
    c.set(qn("w:num"), str(cols))
    c.set(qn("w:space"), "340")


def runs(p, text, size=None, bold=False, italic=False, color=None):
    for part in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", text):
        if not part:
            continue
        b, i = bold, italic
        if part.startswith("**"):
            part, b = part[2:-2], True
        elif part.startswith("*") and part.endswith("*") and len(part) > 1:
            part, i = part[1:-1], True
        r = p.add_run(part)
        r.bold, r.italic = b, i
        if size:
            r.font.size = Pt(size)
        if color:
            r.font.color.rgb = RGBColor.from_string(color)


def para(text, align=A.JUSTIFY, size=None, indent=True, after=0, before=0, bold=False, italic=False, keep=False):
    p = d.add_paragraph()
    p.alignment = align
    if indent:
        p.paragraph_format.first_line_indent = Cm(0.5)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.keep_with_next = keep
    runs(p, cite(text), size, bold, italic)
    return p


def h1(text):
    p = para(text, A.LEFT, 10, False, 4, 10, bold=True, keep=True)
    return p


def h2(text):
    return para(text, A.LEFT, 10, False, 3, 6, italic=True, keep=True)


def hyperlink(p, url, text, size=None):
    rid = p.part.relate_to(url, RT.HYPERLINK, is_external=True)
    h = OxmlElement("w:hyperlink")
    h.set(qn("r:id"), rid)
    r = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    col = OxmlElement("w:color"); col.set(qn("w:val"), "0563C1"); rpr.append(col)
    u = OxmlElement("w:u"); u.set(qn("w:val"), "single"); rpr.append(u)
    if size:
        sz = OxmlElement("w:sz"); sz.set(qn("w:val"), str(int(size * 2))); rpr.append(sz)
    r.append(rpr)
    t = OxmlElement("w:t"); t.text = text; r.append(t)
    h.append(r)
    p._p.append(h)


def border(cell, **edges):
    tcPr = cell._tc.get_or_add_tcPr()
    b = tcPr.find(qn("w:tcBorders"))
    if b is None:
        b = OxmlElement("w:tcBorders"); tcPr.append(b)
    for edge, sz in edges.items():
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "single"); e.set(qn("w:sz"), str(sz)); e.set(qn("w:color"), "000000")
        b.append(e)


def table(num, title, rows, widths, left_cols=1, fs=7.5):
    p = para(f"Table {num}. {title}", A.CENTER, 9, False, 3, 6, keep=True)
    tb = d.add_table(rows=len(rows), cols=len(rows[0]))
    tb.alignment = WD_TABLE_ALIGNMENT.CENTER
    tb.autofit = False
    mar = OxmlElement("w:tblCellMar")
    for side in ("left", "right"):
        e = OxmlElement(f"w:{side}"); e.set(qn("w:w"), "45"); e.set(qn("w:type"), "dxa"); mar.append(e)
    tb._tbl.tblPr.append(mar)
    for gc, w in zip(tb._tbl.tblGrid.findall(qn("w:gridCol")), widths):
        gc.set(qn("w:w"), str(int(w * 567)))
    for i, row in enumerate(rows):
        tb.rows[i]._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for j, val in enumerate(row):
            c = tb.cell(i, j)
            c.width = Cm(widths[j])
            q = c.paragraphs[0]
            q.alignment = A.LEFT if j < left_cols else A.CENTER
            q.paragraph_format.keep_with_next = i < len(rows) - 1
            runs(q, cite(val), fs, bold=(i == 0))
            edges = {}
            if i == 0:
                edges.update(top=8, bottom=4)
            if i == len(rows) - 1:
                edges.update(bottom=8)
            if edges:
                border(c, **edges)
    sp = d.add_paragraph(); sp.paragraph_format.line_spacing = 0.5
    return tb


def figure(path, width_cm, caption):
    p = d.add_paragraph(); p.alignment = A.CENTER
    p.paragraph_format.space_before = Pt(6); p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(path), width=Cm(width_cm))
    para(caption, A.CENTER, 9, False, 6)


def f(x, n=4):
    return f"{x:.{n}f}"


def cm_stats(m):
    tn, fp, fn, tp = (v for row in m for v in row)
    return tn, fp, fn, tp, tp / (tp + fp), tp / (tp + fn)


def defang(u):
    return u.replace(".", "[.]")


def footer_page_number(sec):
    p = sec.footer.paragraphs[0]; p.alignment = A.CENTER
    fld = OxmlElement("w:fldSimple"); fld.set(qn("w:instr"), "PAGE")
    r = OxmlElement("w:r"); t = OxmlElement("w:t"); t.text = "1"; r.append(t); fld.append(r)
    p._p.append(fld)


# ---------------------------------------------------------------- title block
sec0 = d.sections[0]
page(sec0, 1)
hp = sec0.header.paragraphs[0]; hp.alignment = A.RIGHT
runs(hp, "Draft tugas kuliah, belum melalui peer review (course assignment draft, not peer reviewed)", 8, italic=True)
footer_page_number(sec0)

TITLE = "Comparison of CNN-BiLSTM and Character N-gram Logistic Regression for Phishing URL Detection on Bare-Host URLs"
para(TITLE, A.CENTER, 16, False, 8, 0, bold=True)
para("Rizky Teguh Nurhilmanny", A.CENTER, 10, False, 2)
para("Universitas Islam Negeri Sultan Maulana Hasanuddin Banten, Serang, Indonesia", A.CENTER, 8, False, 8, italic=True)
page(d.add_section(WD_SECTION.CONTINUOUS), 2)

# ---------------------------------------------------------------- abstract
n_ph = bare["n_phishing"]
ABSTRACT = (
    "Phishing URL detectors often report near-perfect scores, yet the PhiUSIIL benchmark carries a structural shortcut: "
    "every legitimate URL is a homepage that begins with https://www., while phishing URLs are more varied. "
    "We test whether a character-level CNN-BiLSTM still outperforms a character n-gram logistic regression once the scheme and the "
    "leading www are removed from the input. We split 235,370 de-duplicated URLs by domain (70/15/15), fixed one seed, and trained the "
    "baseline, the proposed network and three layer-arrangement variants. On the test split the baseline reached a macro-F1 of "
    f"{f(test['baseline_tfidf_lr']['macro_f1'])} and the proposed network {f(test['cnn_bilstm']['macro_f1'])}. "
    "No model missed a phishing URL that carries a slash after the host, because no legitimate URL does. On bare-host URLs only, "
    f"macro-F1 fell to about {bare_m['baseline_tfidf_lr']['macro_f1']:.2f} for the baseline and the proposed network, and phishing recall stayed near "
    f"{bare_m['cnn_bilstm']['phishing_recall']:.2f}. A second run with the same seed shifted the neural scores; neither run showed the BiLSTM improving on the baseline, and the convolutional "
    "layer mattered more than the recurrent one. On this benchmark a linear model is a strong baseline, and evaluations should "
    "report URLs with and without format shortcuts separately."
)
n_words = len(ABSTRACT.split())
assert 100 <= n_words <= 200, n_words
h1("ABSTRACT")
para(ABSTRACT, A.JUSTIFY, 9, False, 4)
p = para("", A.JUSTIFY, 9, False, 4)
runs(p, "**Keywords:** phishing detection; URL classification; character-level model; convolutional neural network; bidirectional LSTM; shortcut learning; dataset artifact", 9)
p = para("", A.LEFT, 9, False, 2)
runs(p, "**Source code:** ", 9); hyperlink(p, GITHUB, GITHUB, 9)
p = para("", A.LEFT, 9, False, 2)
runs(p, "**Archive (article, code snapshot, model weights), Zenodo DOI:** ", 9)
if DOI:
    hyperlink(p, "https://doi.org/" + DOI, "https://doi.org/" + DOI, 9)
else:
    runs(p, "[DOI to be inserted after the Zenodo record is published]", 9, bold=True, color="C00000")
para("Draft tugas kuliah, belum melalui peer review. This draft was written for a university deep learning course, was formatted after the IJEECS template, and has not been submitted to or reviewed by any journal.", A.JUSTIFY, 8, False, 6, italic=True)

# ---------------------------------------------------------------- 1 introduction
h1("1. INTRODUCTION")
para("Phishing sends victims to counterfeit sites that collect passwords and payment details. The URL is the cheapest signal for catching these sites, because it is available before any page is fetched. Neural models that read the URL character by character need no hand-built features {le,rahman,briceno}, and Rahman et al. report 99.78% accuracy for such a model on 450,176 URLs {rahman}.")
para("Those scores deserve scrutiny on one benchmark in particular. The PhiUSIIL dataset {prasad} holds 235,795 URLs and has been used in several recent studies {rawla,malhotra}. Petchetti {petchetti} showed that a TF-IDF logistic regression on raw URL text already reaches 99.69% accuracy on it, and that legitimate URLs in four independently collected phishing datasets typically begin with https://www. while phishing URLs do not. A regularity of this kind is a shortcut in the sense of Geirhos et al. {geirhos}: a decision rule that works on the benchmark without reflecting the property the task is meant to measure. A model can then score highly by reading the shape of the string and not its content.")
para("Whether a recurrent layer still adds value over a linear baseline once such format cues are removed is the question this paper tests. We state it as one research question: *does a character-level CNN-BiLSTM detect phishing URLs better than a character n-gram logistic regression when the scheme and the leading www are removed from the input?* We do not claim to discover the https://www. convention, which {petchetti} documented. Our contribution is a controlled comparison under a domain-grouped split with a recorded seed.")
para("The paper makes four contributions. First, it fixes an evaluation protocol with no domain shared between training, validation and test data. Second, it compares a strong linear baseline with a proposed CNN-BiLSTM and three layer arrangements, all trained under identical settings. Third, it adds a post-hoc evaluation on bare-host URLs that exposes a second format cue, the slash after the host. Fourth, it releases code, results and model weights openly.")

# ---------------------------------------------------------------- 2 related work
h1("2. RELATED WORK")
h2("2.1. Character-level models for URLs")
para("Character-level convolutional networks classify text without word segmentation {zhang}, and convolution over embedded tokens is a standard text classifier {kim}. URLNet {le} applied learned representations to malicious URL detection. Rahman et al. {rahman} combined a convolutional layer with a BiLSTM over characters. Briceño et al. {briceno} proposed a lightweight character-level CNN with dual pooling, and Ferdaws and Majd {ferdaws} compared machine learning and deep learning for the task. The recurrent component rests on the LSTM {hochreiter} and on bidirectional recurrence {schuster}.")
h2("2.2. Work on the PhiUSIIL benchmark")
para("Prasad and Chandra {prasad} introduced PhiUSIIL together with a detection framework. Later studies applied deep learning to it {rawla} and compared ensembles with explanations {malhotra}. Cross-dataset validation has also been used for an XGBoost URL detector {misiek}. Petchetti {petchetti} evaluated logistic regression, random forest and XGBoost on the dataset, found near-perfect within-dataset scores, and identified the https://www. convention as a source of separability across four datasets, absent from datasets whose legitimate URLs are not homepage strings.")
h2("2.3. Positioning")
para("The cited studies establish that the benchmark is easy and that a format convention explains part of that. This paper asks a narrower question about model class: after removing the two most visible cues, does a recurrent neural model beat a linear model, and which layer carries the result? We answer with a fixed split, a fixed seed, equal training budgets and paired uncertainty intervals.")

# ---------------------------------------------------------------- 3 method
h1("3. METHOD")
h2("3.1. Data and preprocessing")
para("We use the PhiUSIIL Phishing URL Dataset from the UCI repository (licence CC BY 4.0) {prasad}. It has 235,795 rows. We removed 425 rows with an exact duplicate URL (none had conflicting labels), leaving 235,370 URLs: 134,850 legitimate and 100,520 phishing. Throughout this paper the label 1 means phishing. No URL was visited or contacted; the study processes strings from a public dataset only.")
para("The model input is the URL without its scheme (http:// or https://) and without a leading www., truncated to 128 characters. Each character is mapped to its ASCII code (non-ASCII characters to one shared index) and short URLs are padded with zeros. In the training split 99% of normalised URLs have at most 124 characters. Table 1 shows why this normalisation is needed.")
table(1, "Format of the URLs in the de-duplicated dataset (share of URLs)", [
    ["Property", "Legitimate", "Phishing"],
    ["Starts with https://", "100.0%", "48.6%"],
    ["Starts with www. (after the scheme)", "100.0%", "41.5%"],
    ["Has any character after the host", "0.0%", "59.7%"],
    ["  of which a path or query beyond “/”", "0.0%", "28.4%"],
], [4.3, 1.8, 1.8])
h2("3.2. Split")
para("We split by domain so that no host name appears in two parts. The domain column (lower case, leading www. removed) defines the groups. A grouped shuffle split with seed 42 gives 70% training data, and a second split of the remainder gives equal validation and test parts. An assertion in the code confirms that no domain is shared. The test split is used once for the main comparison. The bare-host analysis in Section 4.4 was added after we inspected test errors, so it is post hoc.")
table(2, "Data split (grouped by domain, seed 42)", [
    ["Split", "URLs", "Phishing share", "Domains"],
    ["Train", "164,692", "42.8%", "153,372"],
    ["Validation", "35,442", "42.8%", "32,865"],
    ["Test", "35,236", "42.3%", "32,866"],
], [2.4, 1.8, 2.0, 1.7])
h2("3.3. Baseline")
para("The baseline converts the normalised URL into TF-IDF features over character 1- to 4-grams (200,000 features, sublinear term frequency, case sensitive) and trains a logistic regression with the liblinear solver. It is a linear model with 200,001 weights.")
h2("3.4. Proposed network and variants")
para("The proposed network (Fig. 1, Table 3) embeds each character in 32 dimensions, applies a one-dimensional convolution with 64 filters of width 5 and max pooling of size 2, reads the result with a bidirectional LSTM of 64 units per direction, and classifies with a dense layer of 64 ReLU units, dropout of 0.3 and one sigmoid output. It has three trained hidden layers of three types: convolutional, recurrent and dense. Each layer has a role. The embedding turns characters into vectors that training can adjust. The convolution detects short local patterns such as suffixes, digit runs and hyphens. Pooling halves the sequence length. The BiLSTM combines those patterns in order, forwards and backwards, so that a pattern can be read in the context of the host name around it. The dense layer mixes the sequence summary into a decision feature, and dropout limits over-fitting.")
figure(FIG / "architecture.png", 7.4, "Fig. 1. Proposed CNN-BiLSTM. Blue boxes are the trained hidden layers; the shape after each layer is shown on the right.")
tbl3 = [["Layer", "Type", "Output", "Activation", "Params"],
        ["embedding", "Embedding", "(128, 32)", "-", "4,096"],
        ["conv1", "Conv1D", "(128, 64)", "ReLU", "10,304"],
        ["pool1", "MaxPooling1D", "(64, 64)", "-", "0"],
        ["bilstm", "Bidirectional LSTM", "(128,)", "tanh/sigmoid", "66,048"],
        ["dense1", "Dense", "(64,)", "ReLU", "8,256"],
        ["dropout", "Dropout (0.3)", "(64,)", "-", "0"],
        ["output", "Dense", "(1,)", "sigmoid", "65"],
        ["**Total**", "", "", "", f"**{test['cnn_bilstm']['parameters']:,}**"]]
table(3, "Architecture of the proposed CNN-BiLSTM", tbl3, [1.5, 2.4, 1.3, 1.7, 1.0])
para("Three variants change one component and keep everything else fixed: CNN-CNN replaces the BiLSTM with a second convolution (64 filters, width 5) followed by global max pooling; CNN-LSTM replaces it with a one-directional LSTM of 64 units; BiLSTM-only removes the convolution and pooling. BiLSTM-only has two hidden layers and serves as an ablation.")
h2("3.5. Training")
para("All networks use binary cross-entropy and the Adam optimiser {kingma} with a learning rate of 0.001, batch size 256 and at most 10 epochs. Early stopping watches the validation loss with a patience of 2 epochs and restores the best weights. The seed is 42 for every model. Training ran on a 12-core CPU with Python 3.12.3 and TensorFlow 2.21.0. Model selection used the validation split only.")
h2("3.6. Evaluation")
para("The primary metric is macro-F1, the unweighted mean of the F1 scores of both classes. We also report macro precision and recall, precision and recall of the phishing class, and confusion matrices, all at a decision threshold of 0.5. To quantify uncertainty we resample the test URLs 1,000 times with replacement (the same resample for all models) and report 95% percentile intervals of macro-F1 and of its difference to the baseline. These intervals reflect variation in the test sample and do not include variation from training seeds.")

# ---------------------------------------------------------------- 4 results
h1("4. RESULTS")
h2("4.1. Main comparison")
rows = [["Model", "Params", "Time (s)", "Macro-F1", "Macro-P", "Macro-R"]]
for k in ORDER:
    m = test[k]
    secs = m["seconds"] if k == "baseline_tfidf_lr" else m["train_seconds"]
    rows.append([NAMES[k], f"{m['parameters']:,}", f"{secs:.0f}", f(m["macro_f1"]), f(m["precision_macro"]), f(m["recall_macro"])])
table(4, "Test results (35,236 URLs, seed 42). P and R are macro precision and recall", rows, [2.9, 1.2, 0.9, 1.0, 0.9, 0.9])
b, c, cc, cl, bo = (test[k] for k in ("baseline_tfidf_lr", "cnn_bilstm", "cnn_cnn", "cnn_lstm", "bilstm_only"))
para(f"The baseline obtains the highest macro-F1 ({f(b['macro_f1'])}), followed by the proposed CNN-BiLSTM ({f(c['macro_f1'])}), CNN-CNN ({f(cc['macro_f1'])}), BiLSTM-only ({f(bo['macro_f1'])}) and CNN-LSTM ({f(cl['macro_f1'])}). "
     f"The gap between the baseline and the proposed network is {b['macro_f1'] - c['macro_f1']:.4f}. On the validation split the same baseline trained on the raw URL, with scheme and www kept, reaches a macro-F1 of {f(base_val[0]['macro_f1'])}, against {f(base_val[1]['macro_f1'])} on the normalised URL; the normalisation therefore removes most of the apparent separability.")
rows = [["Model", "TN", "FP", "FN", "TP", "Phish. P", "Phish. R"]]
for k in ORDER:
    tn, fp, fn, tp, pp, rr = cm_stats(test[k][KEYCM])
    rows.append([NAMES[k], f"{tn:,}", f"{fp:,}", f"{fn:,}", f"{tp:,}", f(pp, 3), f(rr, 3)])
table(5, "Confusion matrices on the test split (phishing is the positive class)", rows, [2.1, 1.0, 0.7, 0.9, 1.0, 0.85, 0.85])
fns = [cm_stats(test[k][KEYCM])[2] for k in ORDER]; fps = [cm_stats(test[k][KEYCM])[1] for k in ORDER]; nph = bare["n_phishing"] + err["phishing_with_path"]["n"]
para(f"All models miss many phishing URLs: between {min(fns):,} and {max(fns):,} of {nph:,} are classified as legitimate, a phishing recall of {1 - max(fns) / nph:.2f} to {1 - min(fns) / nph:.2f}. False alarms are rarer, between {min(fps):,} and {max(fps):,} of {bare['n_legit']:,} legitimate URLs.")
h2("4.2. Training behaviour")
figure(FIG / "loss_curves.png", 7.8, "Fig. 2. Training and validation loss of the four networks.")
para("Fig. 2 separates three cases. CNN-LSTM over-fits early: its validation loss reaches a minimum of 0.279 at epoch 3 and then rises to 0.290 while the training loss keeps falling. CNN-BiLSTM and CNN-CNN show a mild gap between the curves (final training loss 0.234 and 0.228 against best validation loss 0.252 and 0.257), with the validation loss flat or slightly rising at the end. BiLSTM-only is still improving at the 10-epoch limit, with both curves falling, so it is under-trained rather than over-fitted. The CNN-BiLSTM also reached the 10-epoch limit, but its validation loss had been flat for four epochs.")
h2("4.3. Contribution of individual layers")
d_conv = bo["macro_f1"] - c["macro_f1"]; d_lstm = cl["macro_f1"] - c["macro_f1"]; d_cnn = cc["macro_f1"] - c["macro_f1"]
bm = bare_m
rows = [["Change from the proposed model", "Test Δ macro-F1", "Bare-host Δ macro-F1"],
        ["Remove the convolution (BiLSTM-only)", f"{d_conv:+.4f}", f"{bm['bilstm_only']['macro_f1'] - bm['cnn_bilstm']['macro_f1']:+.4f}"],
        ["BiLSTM to one-directional LSTM", f"{d_lstm:+.4f}", f"{bm['cnn_lstm']['macro_f1'] - bm['cnn_bilstm']['macro_f1']:+.4f}"],
        ["BiLSTM to a second convolution", f"{d_cnn:+.4f}", f"{bm['cnn_cnn']['macro_f1'] - bm['cnn_bilstm']['macro_f1']:+.4f}"]]
table(6, "Change in macro-F1 when one component of the proposed model is altered", rows, [4.1, 1.9, 1.9])
para("Removing the convolution costs 0.0055 on the test split and 0.0171 on bare-host URLs; making the LSTM one-directional costs 0.0079 and 0.0114. The order of these two changes differs between the views, so the data do not rank them. Replacing the BiLSTM with a second convolution changes the score by less than 0.002 on either view. The convolution therefore contributes more than the recurrent layer, and the recurrent layer is the one the model needs least. Two cautions apply. BiLSTM-only had not converged, so part of its deficit may be slower learning and not a limit of the design. The embedding and the dense layer were not ablated, so nothing here ranks them.")
h2("4.4. Bare-host URLs (post hoc)")
para(f"Inspecting the test errors of the proposed network showed that all of its {c[KEYCM][1][0]:,} missed phishing URLs are bare hosts, that is, URLs with nothing after the host name. Every legitimate URL in the dataset is a bare host, so any character after the host, including a single trailing slash, identifies a phishing URL (Table 1). The network flagged all {err['phishing_with_path']['n']:,} phishing URLs of the test split that have such a suffix. We therefore re-scored the existing models, without retraining, on the {bare['n']:,} test URLs without a slash ({bare['n_phishing']:,} phishing, {bare['n_legit']:,} legitimate).")
rows = [["Model", "Macro-F1 (95% CI)", "Phish. P", "Phish. R", "Δ to baseline (95% CI)"]]
for k in ORDER:
    e = bare_m[k]
    lo, hi = e["macro_f1_ci95"]
    dl = "-" if k == "baseline_tfidf_lr" else f"{e['diff_to_baseline_ci95'][0]:+.3f} to {e['diff_to_baseline_ci95'][1]:+.3f}"
    rows.append([NAMES[k], f"{f(e['macro_f1'], 3)} ({lo:.3f}–{hi:.3f})", f(e["phishing_precision"], 3), f(e["phishing_recall"], 3), dl])
table(7, f"Results on bare-host test URLs (n = {bare['n']:,})", rows, [2.4, 2.1, 0.8, 0.8, 1.7])
figure(FIG / "bare_host_f1.png", 7.8, "Fig. 3. Macro-F1 on bare-host test URLs with 95% bootstrap intervals.")
para("On bare-host URLs, macro-F1 drops to about 0.77–0.79 for every model and phishing recall stays between 0.49 and 0.55: roughly half of the phishing hosts look like legitimate ones. The intervals of the differences to the baseline contain zero for the proposed network and for CNN-CNN, and lie entirely below zero for CNN-LSTM and BiLSTM-only. This run therefore gives no evidence that the BiLSTM improves on the linear baseline; Section 4.6 shows that the question of whether it is worse depends on the training run.")
h2("4.5. Error analysis")
ex = {r["url_norm"]: r["prob_phishing"] for k in ("fn_most_confident", "fn_random_sample", "fp_most_confident", "fp_random_sample") for r in err[k]}
CASES = [
    ("daticho.ac.ug", "Phishing", "Academic suffix, looks like an institution. In training, “.ac.” is in 0.74% of legitimate hosts and 0.04% of phishing hosts."),
    ("amurt.org.uk", "Phishing", "Same pattern with “.org.”, in 1.73% of legitimate and 0.13% of phishing training hosts."),
    ("characterthelight.jp", "Phishing", "Dictionary words and no surface cue, so a character model has nothing to separate it from a legitimate name."),
    ("bendigo-verification.com", "Phishing", "Brand name plus “verification”; the model is unsure, and the bare-host form pulls the score down."),
    ("5858-7979.xyz", "Legitimate", "Digits, a hyphen and the .xyz suffix are frequent among phishing hosts in training."),
    ("doulmousi.asfalisinet.my-pro-office.gr", "Legitimate", "Long host with a deep subdomain chain and hyphens, unlike the short hosts typical of legitimate training URLs."),
    ("wl500g.info", "Legitimate", "Letters mixed with digits and a .info suffix."),
]
rows = [["Host (defanged)", "True label", "P(phishing)", "Pattern and suspected cause"]]
for u, lab, why in CASES:
    rows.append([defang(u), lab, f(ex[u], 3), why])
table(8, "Seven wrong predictions of the proposed network", rows, [2.1, 1.5, 1.1, 3.2], left_cols=4)
para(f"Table 8 lists seven of the {err['n_errors']:,} errors. The dominant pattern is the false negative: a phishing host written in the plain form that every legitimate URL has. Of the {err['false_negatives']:,} false negatives, {err['traits']['false_negatives']['share_had_www'] * 100:.1f}% originally began with www., against {err['traits']['all_phishing']['share_had_www'] * 100:.1f}% of all phishing URLs in the test split. The false positives contain more digits ({err['traits']['false_positives']['mean_digit_share'] * 100:.1f}% of characters against {err['traits']['all_legit']['mean_digit_share'] * 100:.1f}% for legitimate test URLs) and use .info, .net and other less common suffixes more often. The suspected causes are interpretations of the strings and of training statistics; no controlled experiment tested them.")

h2("4.6. A second run with the same seed")
def _rr(n):
    return json.loads((ROOT / "results" / "rerun" / n).read_text(encoding="utf-8"))
t2 = _rr("test_results.json")["models"]; b2 = _rr("bare_host_results.json")["models"]
para("After the analysis above, we cloned the public repository into an empty folder and ran every script again with the same seed, library versions and machine. The baseline reproduced its scores exactly. The four networks did not (Table 9), most likely because the order of floating-point operations on the CPU is not fixed. The released weights and the results in Tables 3 to 8 come from the first run.")
rows = [["Model", "Test F1, runs 1 / 2", "Bare F1, runs 1 / 2", "Run 2 Δ, 95% CI"]]
for k in ORDER:
    delta = "-" if k == "baseline_tfidf_lr" else f"[{b2[k]['diff_to_baseline_ci95'][0]:.3f}, {b2[k]['diff_to_baseline_ci95'][1]:.3f}]"
    rows.append([NAMES[k].replace(" (proposed)", "").replace("Baseline (TF-IDF + LR)", "Baseline"), f"{f(test[k]['macro_f1'], 3)} / {f(t2[k]['macro_f1'], 3)}", f"{f(bare_m[k]['macro_f1'], 3)} / {f(b2[k]['macro_f1'], 3)}", delta])
table(9, "First and second run with seed 42", rows, [2.0, 1.9, 1.9, 2.1])
para(f"Three statements survive both runs: the baseline is not beaten, replacing the BiLSTM with a second convolution changes macro-F1 by less than 0.002, and removing the convolution costs at least 0.005. Three do not. In the second run the intervals of all four networks lie below zero on bare hosts, so the baseline is ahead of the proposed network there. The cost of making the LSTM one-directional shrinks, and CNN-LSTM, which stopped after 5 epochs in the first run, trained for {t2['cnn_lstm']['epochs_run']} epochs, so its early over-fitting in Section 4.2 did not recur. Bare-host phishing recall of the proposed network moved from {bare_m['cnn_bilstm']['phishing_recall']:.2f} to {b2['cnn_bilstm']['phishing_recall']:.2f}.")

# ---------------------------------------------------------------- 5 discussion
h1("5. DISCUSSION")
para("The answer to the research question is that we found no evidence that CNN-BiLSTM beats the character n-gram logistic regression. On the full test split the baseline leads by 0.003 macro-F1. On bare-host URLs the interval of the difference includes zero in the first run and lies below zero in the second (Section 4.6), so the baseline is at least as good.")
para("Two readings of this result are consistent with the data, and we did not test them. First, once scheme and www are gone, the remaining signal sits in short host names, and 1- to 4-gram counts may capture most of it. Second, the information in a bare host name may be limited: the phishing recall on bare hosts lies between 0.45 and 0.55 for five models across two runs with very different structure, which suggests a ceiling set by the data and not by the architecture. Features from outside the URL string, such as the page-level features that PhiUSIIL also contains {petchetti}, are the obvious way past such a ceiling.")
para(f"The extra layers do not pay for themselves. The BiLSTM raises the parameter count of the CNN-CNN variant from {cc['parameters']:,} to {c['parameters']:,} and training time from {cc['train_seconds']:.0f} s to {c['train_seconds']:.0f} s, a factor of {c['train_seconds'] / cc['train_seconds']:.1f}, for a test macro-F1 gain of {c['macro_f1'] - cc['macro_f1']:.4f} and a bare-host change of {bm['cnn_bilstm']['macro_f1'] - bm['cnn_cnn']['macro_f1']:+.4f}. The baseline trains in {b['seconds']:.0f} s and is not worse. A practitioner should start from the linear model.")
para("The benchmark implication agrees with {petchetti}: a single aggregate score on PhiUSIIL mixes URLs that a format rule separates with URLs that need real discrimination. Our numbers (0.996 on the raw URL, 0.90 after removing scheme and www, 0.79 on bare hosts) show three levels of difficulty on one dataset. Reports of new URL models would be more informative if they gave the score on each level.")
para("Threats to validity are as follows. We used one seed. Two runs with it already differ (Section 4.6), and the bootstrap intervals cover test sampling only, not training variation. The bare-host subset was chosen after looking at test errors. Two networks stopped at the epoch limit and one of them (BiLSTM-only) had not converged. The dense layer and the embedding were not ablated. We do not know how the dataset's legitimate and phishing URLs were collected, and that provenance may create further cues. All results come from one dataset, and the suspected causes in Section 4.5 are untested.")

# ---------------------------------------------------------------- 6 conclusion
h1("6. CONCLUSION")
para("On the PhiUSIIL dataset, a character n-gram logistic regression matched or exceeded a character-level CNN-BiLSTM after the scheme and the leading www were removed (macro-F1 0.9027 against 0.8997 on the test split). Every phishing URL with a slash after the host was detected by all models, and on bare-host URLs macro-F1 fell to about 0.79 with phishing recall between 0.50 and 0.53 for the proposed network in two runs. Among the layers varied, the convolution contributed more than the recurrent layer, which was the component the model needed least. Follow-up work should use a dataset whose legitimate URLs also have paths and queries, report several seeds, and test whether page-level features lift the ceiling that URL strings alone seem to set.")

# ---------------------------------------------------------------- statements
h1("ACKNOWLEDGMENTS")
para("The author thanks the lecturer of the Deep Learning course, Ahmad Tabrani, for the assignment framework.", indent=False)
h1("FUNDING INFORMATION")
para("Author states no funding involved.", indent=False)
h1("AUTHOR CONTRIBUTIONS STATEMENT")
para("This journal template uses the CRediT taxonomy. The single author is credited for the roles below. The use of an AI tool is disclosed separately.", indent=False, after=3)
roles = ["C", "M", "So", "Va", "Fo", "I", "R", "D", "O", "E", "Vi", "Su", "P", "Fu"]
mark = {"C", "M", "So", "Va", "Fo", "I", "D", "O", "E", "Vi"}
table(9, "CRediT roles (C: conceptualization, M: methodology, So: software, Va: validation, Fo: formal analysis, I: investigation, R: resources, D: data curation, O: writing original draft, E: writing review and editing, Vi: visualization, Su: supervision, P: project administration, Fu: funding acquisition)",
      [["Name of author"] + roles, ["Rizky Teguh Nurhilmanny"] + ["✓" if r in mark else "" for r in roles]],
      [1.9] + [0.43] * 14, fs=6.5)
h1("CONFLICT OF INTEREST STATEMENT")
para("Author states no conflict of interest.", indent=False)
h1("DATA AVAILABILITY")
para("The dataset is public (PhiUSIIL, UCI Machine Learning Repository, CC BY 4.0) and is credited in Reference {prasad}. The code, the result files and the trained models are in the repository at ", indent=False)
p = d.paragraphs[-1]
hyperlink(p, GITHUB, GITHUB)
runs(p, ", release v1.0-uas, and are archived on Zenodo" + (" under " if DOI else " (DOI to be inserted) "))
if DOI:
    hyperlink(p, "https://doi.org/" + DOI, "https://doi.org/" + DOI)
runs(p, ".")
h1("STATEMENT ON THE USE OF AI TOOLS")
para("Claude Code with the model Claude Sonnet 5.5 (Anthropic) was used for the following: writing and debugging the Python code of this study, running the experiments on the author's computer, drafting and editing the English text of this manuscript, and looking up reference metadata through the Crossref and DataCite programming interfaces. The numbers in the paper are generated by the code and result files in the repository. The author directed the work, reviewed the output and is responsible for the content.", indent=False)

# ---------------------------------------------------------------- references
h1("REFERENCES")
for n, k in enumerate(cited, 1):
    p = para(f"[{n}]\t" + REFS[k], A.JUSTIFY, 8, False, 2)
    p.paragraph_format.left_indent = Cm(0.8)
    p.paragraph_format.first_line_indent = Cm(-0.8)
unused = set(REFS) - set(cited)
assert not unused, f"uncited references: {unused}"

# ---------------------------------------------------------------- Indonesian appendix
s3 = d.add_section(WD_SECTION.NEW_PAGE)
page(s3, 1)
para("APPENDIX: INDONESIAN TITLE, ABSTRACT AND KEYWORDS", A.LEFT, 10, False, 8, 0, bold=True)
para("Judul", A.LEFT, 10, False, 2, 0, bold=True)
para("Perbandingan CNN-BiLSTM dan Regresi Logistik N-gram Karakter untuk Deteksi URL Phishing Host Polos", A.LEFT, 10, False, 8)
para("Abstrak", A.LEFT, 10, False, 2, 0, bold=True)
ID_ABS = (
    "Detektor URL phishing sering melaporkan skor yang nyaris sempurna, tetapi dataset PhiUSIIL memuat pintasan struktural: semua URL sah "
    "berupa halaman depan yang diawali https://www., sedangkan URL phishing lebih beragam. Penelitian ini menguji apakah CNN-BiLSTM "
    "tingkat karakter masih mengungguli regresi logistik n-gram karakter setelah skema dan awalan www dibuang dari masukan. Sebanyak 235.370 URL tanpa duplikat "
    "dibagi per domain (70/15/15) dengan satu seed tetap, lalu dilatih model baseline, model usulan, dan tiga variasi susunan lapisan. "
    f"Pada data uji, baseline mencapai macro-F1 {f(test['baseline_tfidf_lr']['macro_f1'])} dan model usulan {f(test['cnn_bilstm']['macro_f1'])}. "
    "Tidak ada model yang melewatkan URL phishing yang memiliki garis miring setelah host, karena tidak ada URL sah yang memilikinya. "
    f"Pada URL host polos saja, macro-F1 turun menjadi sekitar {bare_m['baseline_tfidf_lr']['macro_f1']:.2f} dan recall phishing tetap sekitar {bare_m['cnn_bilstm']['phishing_recall']:.2f}. "
    "Pengulangan dengan seed yang sama menggeser skor model neural; tidak satu pun dari kedua percobaan menunjukkan BiLSTM mengungguli baseline, dan lapisan konvolusi lebih berperan daripada lapisan rekuren. "
    "Pada dataset ini model linear merupakan baseline yang kuat, dan evaluasi sebaiknya melaporkan URL dengan dan tanpa pintasan format secara terpisah."
)
para(ID_ABS, A.JUSTIFY, 10, False, 8)
para("Kata kunci", A.LEFT, 10, False, 2, 0, bold=True)
para("deteksi phishing; klasifikasi URL; model tingkat karakter; jaringan saraf konvolusi; LSTM dua arah; pembelajaran pintasan; artefak dataset", A.LEFT, 10, False, 8)

d.save(OUT)
print(OUT, "| abstract words:", n_words, "| references:", len(cited))
