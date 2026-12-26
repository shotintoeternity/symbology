"""Write dist/symbology/styles.html: one line of text in every style. It uses only the built font. Open it in a browser."""
import pathlib, re

NAME = "Symbology"
OUT = pathlib.Path(__file__).resolve().parent.parent / "dist/symbology"
STYLES = re.findall(rf'font-family:"{NAME} (\w+) (\w+)"', (OUT / "symbology.css").read_text("utf-8"))

TEXT = {
    "Khmer": "ព្រះរាជាណាចក្រកម្ពុជា", "Arabic": "الخط لسان اليد وبهجة الضمير", "Hebrew": "בראשית ברא אלהים את השמים",
    "Devanagari": "सत्यमेव जयते नानृतं", "Bengali": "আমার সোনার বাংলা", "Gurmukhi": "ਸਤਿ ਸ੍ਰੀ ਅਕਾਲ", "Gujarati": "ગુજરાતી અક્ષર",
    "Tamil": "யாதும் ஊரே யாவரும்", "Telugu": "తెలుగు లెస్స శ్రీ", "Kannada": "ಕನ್ನಡ ನಾಡು ಶ್ರೀಗಂಧ", "Malayalam": "മലയാളം അക്ഷരം",
    "Sinhala": "සිංහල අකුරු ශ්‍රී ලංකා", "Thai": "ลายมือไทย น้ำใจงาม", "Tibetan": "བོད་ཡིག་མཛེས་པོ", "Ethiopic": "በመጀመሪያው ቃል ነበረ",
    "Chinese": "永和九年 天地玄黄", "Japanese": "いろはにほへと 春", "Korean": "나랏말싸미 한글", "Latin": "In principio erat Verbum",
    "Greek": "Ἐν ἀρχῇ ἦν ὁ λόγος", "Cyrillic": "Въ начале было Слово",
    "Syriac": "ܒܪܫܝܬ ܐܝܬܘܗܝ ܗܘܐ ܡܠܬܐ", "Odia": "ଓଡ଼ିଆ ଅକ୍ଷର ଶ୍ରୀ", "Lao": "ສະບາຍດີ ພາສາລາວ", "Lanna": "ᨣᩤᩴᨾᩮᩥᩬᨦ", "Burmese": "မြန်မာစာ",
    "PhagsPa": "ꡏꡡꡃ ꡣꡡꡙ", "Georgian": "ქართული ანბანი", "Armenian": "Հայոց գրերը", "Newa": "𑐖𑐫 𑐣𑐾𑐥𑐵𑐮", "Nushu": "𛆁𛈬𛇆𛊰𛋆𛊃", "Adlam": "𞤀𞤣𞤤𞤢𞤥 𞤆𞤵𞤤𞤢𞤪", "TaiViet": "ꪎꪱꪣ ꪼꪕ ꪒꪾ",
    "Glagolitic": "Ⰲⱏ ⱀⰰⱍⰰⰾⱑ ⰱⱑ ⱄⰾⱁⰲⱁ",
}
KANA = "いろはにほへと"  # Hentaigana has no kanji
OWN = {"Hentaigana": KANA, "Insular": "In principio erat", "Ume": "བོད་ཡིག་མཛེས་པོ", "Vines": "ႵႠႰႧႳႪႨ", "Birds": "ՀԱՅՈՑ ԳՐԵՐԸ", "Beasts": "СЛОВО БЪ"}  # the ornament is on the capitals
URDU = "خوبصورت تحریر دل کی آواز ہے"
rows = "".join(f'<div><b>{script}<br><i>{style}</i></b><p dir="auto" style="font-family:\'{NAME} {script} {style}\'">'
               f'{URDU if style == "Nastaliq" else OWN.get(style, TEXT[script])}</p></div>' for script, style in STYLES)
(OUT / "styles.html").write_text(f"""<!doctype html><meta charset="utf-8"><title>{NAME} styles</title><link rel="stylesheet" href="symbology.css">
<style>body{{margin:20px;width:1400px;background:#fff;color:#111;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 40px}}
div{{border-bottom:1px solid #ddd;height:92px;display:flex;align-items:center;justify-content:space-between}}
b{{font:600 14px/1.4 "{NAME}";flex:none;width:130px}}i{{font-style:normal;font-weight:400;color:#666}}p{{margin:0;font-size:40px;line-height:2;white-space:nowrap}}</style>
{rows}
""", "utf-8")
