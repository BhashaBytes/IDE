import tkinter as tk
from tkinter.filedialog import asksaveasfilename, askopenfilename
import threading, queue, sys, io, re, os, json, tempfile
from pathlib import Path
from time import time

APP_TITLE = "BhashaBytes IDE — Code in Your Language"
APP_SITE = "#"
SESSION_FILE = Path.home() / ".bb_session.json"
AUTOSAVE_INTERVAL_SEC = 8
MAX_OUTPUT_CHARS = 300_000
RUN_TIMEOUT_SEC = 300

bg = "#151821"
surface = "#212432"
card = "#2c3142"
accent = "#63e7c4"
accent2 = "#3a7bd5"
highlight = "#eb64bf"
code_bg = "#202334"
text_color = "#f1f2f6"
muted = "#9dacbf"

LANG_NAMES = {
    ".tl": "TL-Lang",".hn": "HN-Lang",".bn": "BN-Lang",".sn": "SN-Lang",".mr": "MR-Lang",".od": "OD-Lang",
    ".gj": "GJ-Lang",".pb": "PB-Lang",".kn": "KN-Lang",".tm": "TM-LANG",".ml": "ML_Lang",".hb": "Hybrid-Lang",
}

mapping = {
    "చూపించు": "print", "chuppinchu": "print",
    "తీసుకో": "input", "tisuko": "input",
    "ఒకవేళ": "if", "okavela": "if",
    "ఒకవెలలేదా": "elif", "okavelaledha": "elif",
    "లేదా": "else", "ledha": "else",
    "కొసం": "for", "kosam": "for",
    "అయితే": "while", "ayithe": "while",
    "నివారణ్చు": "def", "nivarinchu": "def",
    "వర్గం": "class", "vargam": "class",
    "తిరిగి ఇవ్వు": "return", "tirigiivvu": "return",
    "అగ్గు": "break", "aggu": "break",
    "కొనసాగించు": "continue", "konasaginchu": "continue",
    "దిగుమతి": "import", "digumati": "import",
    "నుండి": "from", "nundi": "from",
    "గా": "as", "ga": "as",
    "తో": "with", "tho": "with",
    "ప్రయత్నించు": "try", "prayatninchu": "try",
    "తప్పు": "except", "tappa": "except",
    "చివరగా": "finally", "chivariga": "finally",
    "నిజం": "True", "nijam": "True",
    "అబద్ధం": "False", "abaddham": "False",
    "ఏదీ లేదు": "None", "ediledu": "None",
    "లేకపోతే": "or", "lekapothe": "or",

    "প্রিন্ট": "print", "dekhao": "print",
    "ইনপুট": "input", "inpuṭ": "input",
    "যদি": "if", "jodi": "if",
    "নতুবা": "elif", "notuba": "elif",
    "অন্যথায়": "else", "onyothay": "else",
    "জন্য": "for", "jonno": "for",
    "যখন": "while", "jokhon": "while",
    "ফাংশন": "def", "fankshan": "def",
    "শ্রেণী": "class", "shreni": "class",
    "ফিরিয়ে_দাও": "return", "phiriye_dao": "return",
    "ভাঙো": "break", "bhango": "break",
    "চালিয়ে_যাও": "continue", "chaliye_jao": "continue",
    "ইমপোর্ট": "import", "importo": "import",
    "থেকে": "from", "theke": "from",
    "হিসেবে": "as", "hisebe": "as",
    "সহ": "with", "shoho": "with",
    "চেষ্টা": "try", "cheshta": "try",
    "ব্যতিক্রম": "except", "byatikrom": "except",
    "অবশেষে": "finally", "oboshese": "finally",
    "সত্য": "True", "shotto": "True",
    "মিথ্যা": "False", "mithya": "False",
    "কিছুই_না": "None", "kichui_na": "None",
    "অথবা": "or", "othoba": "or",

    "दर्शय": "print", "darshaya": "print",
    "गृहय": "input", "grahaya": "input",
    "यदि": "if", "yadi": "if",
    "अन्यदि": "elif", "anyadi": "elif",
    "अन्यथा": "else", "anyatha": "else",
    "अर्थम्": "for", "artham": "for",
    "यावत्": "while", "yavat": "while",
    "निर्वपय": "def", "nirupaya": "def",
    "वर्ग": "class", "varga": "class",
    "निवर्तय": "return", "nivartaya": "return",
    "विच्छेद": "break", "vicched": "break",
    "प्रवर्तय": "continue", "pravartaya": "continue",
    "आयातय": "import", "aayataya": "import",
    "यस्मात्": "from", "yasmad": "from",
    "रूपेण": "as", "rupena": "as",
    "सह": "with", "saha": "with",
    "प्रयत्न": "try", "prayatna": "try",
    "विना": "except", "vina": "except",
    "अन्ततः": "finally", "antatah": "finally",
    "सत्य": "True", "satya": "True",
    "मिथ्या": "False", "mithya": "False",
    "शून्य": "None", "shunya": "None",
    "वा": "or", "va": "or",

    "दाखवा": "print", "dakhava": "print",
    "घ्या": "input", "ghya": "input",
    "जर": "if", "jar": "if",
    "अन्यजर": "elif", "anyajar": "elif",
    "अन्यथा": "else", "anyatha": "else",
    "साठी": "for", "sathi": "for",
    "जोपर्यंत": "while", "joparyant": "while",
    "परिभाषक": "def", "paribhashakara": "def",
    "वर्ग": "class", "varg": "class",
    "परतद्या": "return", "paratdya": "return",
    "थांबा": "break", "thamba": "break",
    "चालू ठेवा": "continue", "chalutheva": "continue",
    "आयात करा": "import", "aayatkara": "import",
    "पासून": "from", "pasun": "from",
    "म्हणून": "as", "mhanun": "as",
    "सोबत": "with", "sobat": "with",
    "प्रयत्न करा": "try", "prayatnakara": "try",
    "शिवाय": "except", "sivay": "except",
    "शेवटी": "finally", "shevti": "finally",
    "खरे": "True", "khare": "True",
    "खोटे": "False", "khote": "False",
    "काहीनाही": "None", "kahinahi": "None",
    "किंवा": "or", "kinva": "or",

    "ଦେଖାନ୍ତୁ": "print", "dekhantu": "print",
    "ନେଅନ୍ତୁ": "input", "neantu": "input",
    "ଜୋଡି": "if", "jodi": "if",
    "ନହିଲେଜୋଡି": "elif", "nahilejodi": "elif",
    "ନହିଲେ": "else", "nahile": "else",
    "ପାଇଁ": "for", "pain": "for",
    "ଜେପୋରି": "while", "jepori": "while",
    "ପରିଭାଷକାର": "def", "paribhasakara": "def",
    "ଶ୍ରେଣୀ": "class", "sreni": "class",
    "ଫେରିଦାନ୍ତୁ": "return", "pheridianthu": "return",
    "ଭଙ୍ଗିଦା": "break", "bhangida": "break",
    "ଜରିରଖ": "continue", "jarirakh": "continue",
    "ଆୟାତକାର": "import", "aayatkara": "import",
    "ରୁ": "from", "ru": "from",
    "ରୂପେ": "as", "rupe": "as",
    "ସହିତ": "with", "sahita": "with",
    "ଚେଷ୍ଟାକରା": "try", "chestakara": "try",
    "ଛାଡ": "except", "chhada": "except",
    "ସେସାରେ": "finally", "sesare": "finally",
    "ସତ୍ୟ": "True", "satya": "True",
    "ମିଥ୍ୟା": "False", "mithya": "False",
    "କିଛିନାହିଁ": "None", "kichhinahi": "None",
    "କିମ୍ବା": "or", "kimba": "or",

      "બતાવો": "print", "batavo": "print",
      "લાવજો": "input", "lavjo": "input",
      "જો": "if", "jodi": "if",
      "નહિતોજો": "elif", "nahilejo": "elif",
      "નહિતો": "else", "nahile": "else",
      "માટે": "for", "mate": "for",
      "જ્યાંસુધી": "while", "jyasudhi": "while",
      "પરિભાષો": "def", "paribhasho": "def",
      "વર્ગ": "class", "varg": "class",
      "પછાાપો": "return", "pachhaapo": "return",
      "તોડો": "break", "toddo": "break",
      "ચલુરાખો": "continue", "chalurakho": "continue",
      "આયાતકરો": "import", "aayatkaro": "import",
      "થી": "from", "thi": "from",
      "તરિકે": "as", "tarike": "as",
      "સાથે": "with", "sathe": "with",
      "પ્રયત્નકરો": "try", "prayatnkaro": "try",
      "સિવાય": "except", "sivay": "except",
      "અંતેમાં": "finally", "antema": "finally",
      "સાચું": "True", "sachu": "True",
      "ખોટું": "False", "khotu": "False",
      "કૈનનથી": "None", "kainnathi": "None",
      "અથવા": "or", "athava": "or",

      "ਦਿਖਾਓ": "print", "dikhao": "print",
      "ਲੇਜਾ": "input", "leja": "input",
      "ਜੇ": "if", "je": "if",
      "ਨਹੀਂਜੇ": "elif", "nahije": "elif",
      "ਨਹੀਂਤਾਂ": "else", "nahintan": "else",
      "ਲਈ": "for", "lai": "for",
      "ਜਦਤੱਕ": "while", "jadtak": "while",
      "ਪਰਿਭਾਸ਼ਾਕਰੋ": "def", "paribhashakaro": "def",
      "ਵਰਗ": "class", "varg": "class",
      "ਵਾਪਸਦਿਓ": "return", "wapisdeo": "return",
      "ਤੋੜਦਿਓ": "break", "tordeo": "break",
      "ਜਾਰੀਰੱਖੋ": "continue", "jarirakho": "continue",
      "ਆਯਾਤਕਰੋ": "import", "aayatkaro": "import",
      "ਤੋਂ": "from", "to": "from",
      "ਦੇਤੌਰਤੇ": "as", "detaurte": "as",
      "ਨਾਲ": "with", "naal": "with",
      "ਕੋਸ਼ਿਸ਼ਕਰੋ": "try", "koshishkaro": "try",
      "ਤੋਂਇਲਾਵਾ": "except", "toillawa": "except",
      "ਅਖੀਰਕਰੇ": "finally", "akhirkare": "finally",
      "ਸੱਚ": "True", "sach": "True",
      "ਝੂਠ": "False", "jhuth": "False",
      "ਕੁਝਨਹੀਂ": "None", "kuchnahi": "None",
      "ਜਾਂ": "or", "jam": "or",

    "ಮುದ್ರಿಸು": "print", "mudrisu": "print",
    "ಒಳತೆಗೆಯು": "input", "olategayu": "input",
    "ಒಂದೇ": "if", "onde": "if",
    "ಅಥವಾ_ಒಂದೇ": "elif", "athava_onde": "elif",
    "ಅಥವಾ": "else", "athava": "else",
    "ಗಾಗಿ": "for", "gaagi": "for",
    "ವರೆಗೆ": "while", "varege": "while",
    "ವಿವರಣೆ": "def", "vivarane": "def",
    "ವರ್ಗ": "class", "varga": "class",
    "ಮರಳಿ": "return", "marali": "return",
    "ಮುರಿ": "break", "muri": "break",
    "ಮುಂದುವರಿಸು": "continue", "munduvarisu": "continue",
    "ಆಮದು": "import", "aamadu": "import",
    "ಇಂದ": "from", "inda": "from",
    "ಹೆಸರಿನಲ್ಲಿ": "as", "hesarinalli": "as",
    "ಜೊತೆಗೆ": "with", "joteghe": "with",
    "ಪ್ರಯತ್ನಿಸು": "try", "prayatnisu": "try",
    "ವ್ಯತ್ಯಾಸ": "except", "vyatyaasa": "except",
    "ಕೊನೆಯಲ್ಲಿ": "finally", "koneyalli": "finally",
    "ಸತ್ಯ": "True", "satya": "True",
    "ಸುಳ್ಳು": "False", "sullu": "False",
    "ಶೂನ್ಯ": "None", "shoonya": "None",
    "ಅಥವಾ_": "or", "athava_": "or",

    "காட்டிடு": "print", "kaattidu": "print",
    "எடுத்து": "input", "eduthu": "input",
    "என்றால்": "if", "enraal": "if",
    "இல்லை_என்றால்": "elif", "illainraal": "elif",
    "இல்லை": "else", "illai": "else",
    "காக": "for", "kaga": "for",
    "போது": "while", "pothu": "while",
    "வரையிடு": "def", "varaiyidu": "def",
    "வகுப்பு": "class", "vaguppu": "class",
    "திருப்பிடு": "return", "thiruppidu": "return",
    "நிறுத்திடு": "break", "niruthidu": "break",
    "தொடரிடு": "continue", "thodaridu": "continue",
    "உள்ளிடு": "import", "ulkollu": "import",
    "இருந்து": "from", "irundhu": "from",
    "ஆக": "as", "aaga": "as",
    "உடன்": "with", "udan": "with",
    "முயற்சிடு": "try", "muyarchidu": "try",
    "தவிர": "except", "thavira": "except",
    "இறுதியில்": "finally", "iruthil": "finally",
    "உண்மை": "True", "unmai": "True",
    "பொய்": "False", "poi": "False",
    "ஒன்றுமில்லை": "None", "onrumillai": "None",
    "அல்லது": "or", "allatu": "or",

   "കാണിക്കുക":"print","kaanikku":"print",
   "എടുക്കുക":"input","eduthu":"input",
   "എങ്കിൽ":"if","enkil":"if",
   "അഥവാ എങ്കിൽ":"elif","athavaenkil":"elif",
   "അല്ലെങ്കിൽ":"else","allenkil":"else",
   "വേണ്ടി":"for","vendiy":"for",
   "കാലം":"while","kalam":"while",
   "പരിഭാഷിക്കുക":"def","paribhashikku":"def",
   "വിഭാഗം":"class","vibhagam":"class",
   "തിരിച്ച്":"return","tirichu":"return",
   "മുറിക്കുക":"break","murikku":"break",
  "തുടരുക":"continue","thudaru":"continue",
  "അകത്തു വരുത്തുക":"import","akathuvaru":"import",
  "നിന്ന്":"from","ninnum":"from",
  "ആയായി":"as","ayitu":"as",
  "കൂടെ":"with","koodi":"with",
  "ശ്രമിക്കുക":"try","sramikku":"try",
  "വിട്ട്":"except","vitte":"except",
  "അവസാനത്ത്":"finally","avasanam":"finally",
  "സത്യം":"True","satya":"True",
  "മിഥ്യ":"False","mithya":"False",
  "ഒന്നുമില്ല":"None","onnumilla":"None",
  "allengil":"or","അല്ലെങ്കില്":"or",

    "दिखाओ": "print", "dikhao": "print",
    "लेआओ": "input", "lejao": "input",
    "अगर": "if", "agar": "if",
    "वरना अगर": "elif", "warnaagar": "elif",
    "वरना": "else", "warna": "else",
    "केलिए": "for", "kelie": "for",
    "जबतक": "while", "jabtak": "while",
    "परिभाषा_करो": "def", "paribhashakaro": "def",
    "वर्ग": "class", "varg": "class",
    "लौटाओ": "return", "lautao": "return",
    "तोड़दो": "break", "toddo": "break",
    "जारी_रखो": "continue", "jaario": "continue",
    "आयात_करो": "import", "aayatkaro": "import",
    "से": "from", "se": "from",
    "के_रूप_में": "as", "saath": "as",
    "साथ": "with", "ke_saath": "with",
    "कोशिश_करो": "try", "koshishkaro": "try",
    "सिवाय": "except", "sivay": "except",
    "अंत_में": "finally", "antme": "finally",
    "सच": "True", "sach": "True",
    "झूठ": "False", "jhooth": "False",
    "कुछनहीं": "None", "kuchnahin": "None",
    "या": "or", "ya": "or",


}


# State
file_path = ""
last_save_ts = 0.0
text_dirty = False
run_thread = None
input_queue = queue.Queue()
waiting_for_input = threading.Event()
prompt_line_index = None  

def detect_lang_badge(path: str) -> str:
    return LANG_NAMES.get(Path(path).suffix.lower(), "Unknown")

def replace_tokens(code):
    patterns = []
    for k in sorted(mapping.keys(), key=len, reverse=True):
        esc = re.escape(k)
        patterns.append((re.compile(r"(?<!\w)"+esc+r"(?!\w)", flags=re.UNICODE), mapping[k]))
    for pat, rep in patterns:
        code = pat.sub(rep, code)
    return code

def open_file():
    global file_path, text_dirty
    p = askopenfilename(filetypes=[("Source Files","*.tl *.hn *.bn *.sn *.mr *.od *.gj *.pb *.kn *.tm *.ml *.hb *.py"),("All Files","*.*")])
    if p:
        with open(p,'r',encoding='utf-8') as f:
            editor.delete('1.0',tk.END)
            editor.insert('1.0', f.read())
            file_path = p
            badge_var.set(detect_lang_badge(p))
            text_dirty = False
            save_session()

def save_as():
    global file_path, last_save_ts, text_dirty
    p = asksaveasfilename(defaultextension="", filetypes=[
        ("Telugu","*.tl"),("Hindi","*.hn"),("Bengali","*.bn"),("Sanskrit","*.sn"),
        ("Marathi","*.mr"),("Odia","*.od"),("Gujarati","*.gj"),("Punjabi","*.pb"),
        ("Kannada","*.kn"),("Tamil","*.tm"),("Malayalam","*.ml"),("Hybrid","*.hb"),
        ("Python","*.py"),("All Files","*.*")])
    if not p: return
    if not Path(p).suffix:
        p = p + ".hb"
    with open(p,'w',encoding='utf-8') as f:
        f.write(editor.get('1.0',tk.END))
    file_path = p
    badge_var.set(detect_lang_badge(p))
    text_dirty = False
    last_save_ts = time()
    save_session()

def save_file():
    global last_save_ts, text_dirty
    if not file_path:
        return save_as()
    with open(file_path,'w',encoding='utf-8') as f:
        f.write(editor.get('1.0',tk.END))
    text_dirty = False
    last_save_ts = time()

def autosave_tick():
    global last_save_ts, text_dirty
    try:
        if text_dirty and (time() - last_save_ts) >= AUTOSAVE_INTERVAL_SEC:
            if file_path:
                save_file()
            else:
                scratch = Path(tempfile.gettempdir()) / "bb_scratch.hb"
                with open(scratch,'w',encoding='utf-8') as f:
                    f.write(editor.get('1.0',tk.END))
    finally:
        root.after(1000, autosave_tick)

def append_output(s):
    def _():
        output.config(state=tk.NORMAL)

        current = output.get("1.0", tk.END)
        if len(current) + len(s) > MAX_OUTPUT_CHARS:
            output.delete("1.0", "1.0+"+str(len(s))+"c")
        output.insert(tk.END, s)
        output.see(tk.END)
        output.config(state=tk.NORMAL)
    root.after(0, _)

class StdPipe(io.TextIOBase):
    def write(self, s):
        if s:
            append_output(s)
        return len(s)

def send_input(event=None):
    global prompt_line_index
    if not waiting_for_input.is_set():
        return "break"

    if not prompt_line_index:

        ans = output.get("end-1c linestart", "end-1c").strip()
    else:

        ans_line_start = output.index(prompt_line_index + " +1l linestart")
        ans = output.get(ans_line_start, "end-1c").strip()
    input_queue.put(ans)
    waiting_for_input.clear()
    append_output("\n")
    prompt_line_index = None
    return "break"

def run_code_thread(code_to_run):
    global prompt_line_index
    sys_stdout = sys.stdout
    sys_stderr = sys.stderr
    sys_stdin = sys.stdin
    sys.stdout = StdPipe()
    sys.stderr = StdPipe()
    local_globals = {}

    def builtin_input(prompt=""):
        global prompt_line_index

        append_output(str(prompt) + "\n")

        def mark():
            nonlocal prompt
            return output.index("end-2l linestart")   

        idx_holder = {}
        def set_idx():
            idx_holder["idx"] = output.index("end-2l linestart")
        root.after(0, set_idx)

        while "idx" not in idx_holder:
            pass
        prompt_line_index = idx_holder["idx"]

        waiting_for_input.set()
        try:
            val = input_queue.get(timeout=RUN_TIMEOUT_SEC)
        except queue.Empty:
            waiting_for_input.clear()
            return ""
        return val

    local_globals["input"] = builtin_input
    try:
        exec(code_to_run, local_globals, local_globals)
    except SystemExit:
        pass
    except Exception as e:
        append_output(f"{type(e).__name__}: {e}\n")
    finally:
        sys.stdout = sys_stdout
        sys.stderr = sys_stderr
        sys.stdin = sys_stdin
        waiting_for_input.clear()
        prompt_line_index = None

def run_code():
    global run_thread
    code = editor.get("1.0", tk.END)
    translated = replace_tokens(code)
    output.config(state=tk.NORMAL)
    output.delete('1.0', tk.END)
    output.config(state=tk.NORMAL)
    run_thread = threading.Thread(target=run_code_thread, args=(translated,), daemon=True)
    run_thread.start()

def on_modified(_=None):
    global text_dirty
    if editor.edit_modified():
        text_dirty = True
        editor.edit_modified(False)

def save_session():
    try:
        SESSION_FILE.write_text(json.dumps({"path": file_path}, ensure_ascii=False), encoding="utf-8")
    except Exception:
        pass

def restore_session():
    global file_path
    try:
        if SESSION_FILE.exists():
            data = json.loads(SESSION_FILE.read_text(encoding="utf-8"))
            p = data.get("path") or ""
            if p and Path(p).exists():
                with open(p,'r',encoding='utf-8') as f:
                    editor.insert("1.0", f.read())
                file_path = p
                badge_var.set(detect_lang_badge(p))
    except Exception:
        pass


root = tk.Tk()
root.title(APP_TITLE)
root.geometry("1080x780")
root.configure(bg=bg)

menu = tk.Menu(root, tearoff=0, bg=surface, fg=text_color)
filemenu = tk.Menu(menu, tearoff=0, bg=surface, fg=text_color)
filemenu.add_command(label="Open", command=open_file, accelerator="Ctrl+O")
filemenu.add_command(label="Save", command=save_file, accelerator="Ctrl+S")
filemenu.add_command(label="Save As", command=save_as, accelerator="Ctrl+Shift+S")
filemenu.add_separator()
filemenu.add_command(label="Exit", command=root.quit)
menu.add_cascade(label="File", menu=filemenu)
rmenu = tk.Menu(menu, tearoff=0, bg=surface, fg=text_color)
rmenu.add_command(label="Run", command=run_code, accelerator="F5")
menu.add_cascade(label="Run", menu=rmenu)
help_menu = tk.Menu(menu, tearoff=0, bg=surface, fg=text_color)
help_menu.add_command(label="Open Website", command=lambda: os.system(f'start {APP_SITE}' if os.name=='nt' else f'xdg-open {APP_SITE}'))
menu.add_cascade(label="Help", menu=help_menu)
root.config(menu=menu)

header = tk.Frame(root, bg=bg)
header.pack(fill=tk.X, padx=12, pady=(12,6))
title = tk.Label(header, text="BhashaBytes IDE", bg=bg, fg=accent, font=("Montserrat", 18, "bold"))
title.pack(side=tk.LEFT)
badge_var = tk.StringVar(value="No file")
badge = tk.Label(header, textvariable=badge_var, bg=accent2, fg="#0f1320", font=("Montserrat", 10, "bold"), padx=10, pady=4)
badge.pack(side=tk.RIGHT)

editor_frame = tk.Frame(root, bg=bg)
editor_frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0,8))
editor = tk.Text(editor_frame, wrap=tk.NONE, bg=code_bg, fg=accent, insertbackground=accent, font=("Fira Code", 13), relief=tk.FLAT)
editor.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)
editor_scroll_y = tk.Scrollbar(editor_frame, orient=tk.VERTICAL, command=editor.yview)
editor.configure(yscrollcommand=editor_scroll_y.set)
editor_scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
editor.bind("<<Modified>>", on_modified)

ctrl = tk.Frame(root, bg=bg)
ctrl.pack(fill=tk.X, padx=12, pady=(0,8))
run_btn = tk.Button(ctrl, text="Run (F5)", command=run_code, bg=highlight, fg="#0f1320", font=("Montserrat", 11, "bold"), relief=tk.FLAT)
run_btn.pack(side=tk.LEFT, padx=(0,8), pady=6)
open_btn = tk.Button(ctrl, text="Open", command=open_file, bg=card, fg=text_color, font=("Montserrat", 10), relief=tk.FLAT)
open_btn.pack(side=tk.LEFT, padx=6)
save_btn = tk.Button(ctrl, text="Save", command=save_file, bg=card, fg=text_color, font=("Montserrat", 10), relief=tk.FLAT)
save_btn.pack(side=tk.LEFT, padx=6)
saveas_btn = tk.Button(ctrl, text="Save As", command=save_as, bg=card, fg=text_color, font=("Montserrat", 10), relief=tk.FLAT)
saveas_btn.pack(side=tk.LEFT, padx=6)

output_frame = tk.Frame(root, bg=bg)
output_frame.pack(fill=tk.BOTH, expand=False, padx=12, pady=(0,12))
out_label = tk.Label(output_frame, text="Output (type answer on the next line and press Ctrl+Enter)", bg=bg, fg=muted, font=("Montserrat", 10))
out_label.pack(anchor="w", pady=(0,6))
output = tk.Text(output_frame, height=12, bg="#000814", fg="#b7f5e1", insertbackground=accent, font=("Fira Code", 12), wrap=tk.NONE, relief=tk.FLAT)
output.pack(fill=tk.BOTH, expand=True)
output.bind("<Control-Return>", send_input)
send_btn = tk.Button(output_frame, text="Send Input (Ctrl+Enter)", command=send_input, bg=accent, fg="#0f1724", font=("Montserrat", 10, "bold"), relief=tk.FLAT)
send_btn.pack(pady=(8,0))


root.bind("<Control-o>", lambda e: open_file())
root.bind("<Control-s>", lambda e: save_file())
root.bind("<Control-S>", lambda e: save_as())
root.bind("<F5>", lambda e: run_code())

def save_session():
    try:
        SESSION_FILE.write_text(json.dumps({"path": file_path}, ensure_ascii=False), encoding="utf-8")
    except Exception:
        pass

def restore_session():
    global file_path
    try:
        if SESSION_FILE.exists():
            data = json.loads(SESSION_FILE.read_text(encoding="utf-8"))
            p = data.get("path") or ""
            if p and Path(p).exists():
                with open(p,'r',encoding='utf-8') as f:
                    editor.insert("1.0", f.read())
                file_path = p
                badge_var.set(detect_lang_badge(p))
    except Exception:
        pass

restore_session()
autosave_tick()
root.mainloop()
