/* =========================================================================
   Live demos for 2147330 Programming Methodology (no libraries needed).
   Load this file before slides.js. Every demo draws a sensible state on load
   and jumps to its final state when printed, so it also reads well in the PDF.

   1. Runnable Python      <pre class="code" data-run>…</pre>
      Adds ▶ Run / Reset. The code is editable during class. Python is
      Pyodide (CPython compiled to WebAssembly), loaded from a CDN on the first
      click; each run gets a fresh namespace. Needs an internet connection.
      Optional data-setup="id": the text of <script type="text/plain" id="id"> runs
      first, unseen (Ch7 uses it to keep a long class off the box).

   2. Names → objects      <div class="demo" data-demo="names" data-preset="alias"></div>
      Steps through a short program and draws which name refers to which object.
      presets: alias | rebind | func | default   (Ch1)   self | two | shared   (Ch2)   leak   (Ch4)
      An object's text may hold "\n": the first line is a header, the rest are attributes.

   3. Code-smell spotter   <div class="demo smells" data-demo="smells"><pre class="code">…
                             <span class="sm" data-smell="Magic number">line</span>…</pre></div>
      Click a line to reveal its smell; a counter and a "Reveal all" button are added.

   4. Representation swap  <div class="demo" data-demo="swap"><script type="application/json">…</script></div>   (Ch4)
      Swaps a class's internal representation and shows, per line of client code,
      which lines survive. The JSON (versions, clients, real results) comes from the build script.

   Ch3 adds two demos (search "Exception flow" and "Test runner" further down):
      <div class="demo" data-demo="raise" data-preset="bills"></div>
         the call stack while an exception travels up it, with finally and the catching except.
      <div class="demo" data-demo="pytest" data-module="fees">
        <script type="text/plain" data-role="setup">…optional hidden module code…</script>
        <pre class="code" data-role="impl">…editable module code…</pre>
        <pre class="code" data-role="tests">…test file…</pre></div>
         ▶ Run tests runs the tests in Pyodide with a small pytest stand-in
         (fixture, mark.parametrize, raises) and shows red/green rows.

   Ch5 also adds: names presets refcount | classvar (reference counts, class vs instance
   variables), and a method-dispatch stepper (search near the end of this file):
      <div class="demo" data-demo="dispatch" data-preset="pets|shapes"></div>

   Ch6 adds a Strategy swapper and an Observer event bus (search near the end):
      <div class="demo" data-demo="strategy"></div>
      <div class="demo" data-demo="observer"></div>

   Ch7 adds an event-loop timeline and a button click state machine:
      <div class="demo" data-demo="loop"></div>
      <div class="demo" data-demo="button"></div>

   Ch10 adds an async task timeline, a semaphore-limit chart and a frozen-game demo (at the end):
      <div class="demo" data-demo="async"></div>
      <div class="demo" data-demo="sem"></div>
      <div class="demo" data-demo="frozen"></div>

   Ch8 adds a request/response inspector (at the end):
      <div class="demo" data-demo="http"><script type="application/json">{"exchanges": […]}</script></div>
      The exchanges are real ones, recorded by tools/record_http.py; nothing is fetched live.
   Ch7 adds a scrolling camera (shift_world vs Camera, at the end):
      <div class="demo" data-demo="camera"></div>
   Ch9 adds a race-condition stepper and a timeline of the case study:
      <div class="demo" data-demo="race"></div>
      <div class="demo" data-demo="gantt"><script type="application/json">…</script></div>
   ========================================================================= */
(function () {
  "use strict";

  var esc = function (s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  };

  /* -----------------------------------------------------------------------
     1. Runnable Python (Pyodide)
     ----------------------------------------------------------------------- */
  var PYODIDE_URL = "https://cdn.jsdelivr.net/pyodide/v0.27.2/full/";
  var pyReady = null;
  var queue = Promise.resolve();
  function loadPython() {
    if (pyReady) return pyReady;
    pyReady = new Promise(function (resolve, reject) {
      var s = document.createElement("script");
      s.src = PYODIDE_URL + "pyodide.js";
      s.onload = function () { window.loadPyodide({ indexURL: PYODIDE_URL }).then(resolve, reject); };
      s.onerror = function () { pyReady = null; reject(new Error("Could not load Python. Are you online?")); };
      document.head.appendChild(s);
    });
    return pyReady;
  }

  // Keep only the student's own frames from a Pyodide traceback.
  function shortTraceback(msg) {
    var lines = String(msg).replace(/\s+$/, "").split("\n");
    var keep = [], i;
    for (i = 0; i < lines.length; i++) {
      if (/File "<exec>"/.test(lines[i])) {
        keep.push(lines[i].replace('"<exec>"', '"cell"'));
        if (i + 1 < lines.length && /^\s{4}\S/.test(lines[i + 1]) && !/^\s+File /.test(lines[i + 1])) keep.push(lines[i + 1]);
      }
    }
    var last = lines[lines.length - 1];
    return (keep.length ? "Traceback (most recent call last):\n" + keep.join("\n") + "\n" : "") + last;
  }

  document.querySelectorAll("pre.code[data-run]").forEach(function (pre) {
    var original = pre.innerHTML;
    var box = document.createElement("div");
    box.className = "runbox";
    pre.parentNode.insertBefore(box, pre);
    box.appendChild(pre);
    pre.setAttribute("contenteditable", "true");
    pre.setAttribute("spellcheck", "false");

    var bar = document.createElement("div");
    bar.className = "run-bar";
    bar.innerHTML = '<button type="button" class="run">▶ Run</button>' +
      '<button type="button" class="ghost reset">Reset</button>' +
      '<span class="status">Edit the code, then run it: Python runs in this browser.</span>';
    var out = document.createElement("pre");
    out.className = "run-out";
    box.appendChild(bar);
    box.appendChild(out);

    var runBtn = bar.querySelector(".run"), status = bar.querySelector(".status");
    runBtn.addEventListener("click", function (e) {
      e.stopPropagation();
      runBtn.disabled = true;
      status.textContent = pyReady ? "Running…" : "Loading Python (about 10 s the first time)…";
      out.textContent = "";
      // Pyodide has one stdout: queue runs so two boxes never share it.
      queue = queue.then(loadPython).then(function (py) {
        var buf = [];
        py.setStdout({ batched: function (s) { buf.push(s); } });
        py.setStderr({ batched: function (s) { buf.push(s); } });
        var ns = py.globals.get("dict")();
        var finish = function () { ns.destroy(); runBtn.disabled = false; status.textContent = "Done. Edit and run again, or Reset."; };
        var code = pre.innerText, sid = pre.getAttribute("data-setup"), sc = sid && document.getElementById(sid);
        if (sc) code = sc.textContent + "\n" + code;      // hidden setup code (data-setup="id" of a script tag)
        return py.runPythonAsync(code, { globals: ns }).then(function (r) {
          if (r !== undefined && r !== null) {
            buf.push(String(r));
            if (r && typeof r.destroy === "function") r.destroy();
          }
          out.textContent = buf.join("\n");
          finish();
        }, function (err) {
          out.textContent = buf.join("\n");
          var span = document.createElement("span");
          span.className = "err";
          span.textContent = (buf.length ? "\n" : "") + shortTraceback(err.message);
          out.appendChild(span);
          finish();
        });
      }).catch(function (err) {
        status.textContent = err.message;
        runBtn.disabled = false;
      });
    });
    bar.querySelector(".reset").addEventListener("click", function (e) {
      e.stopPropagation();
      pre.innerHTML = original;
      out.textContent = "";
      status.textContent = "Back to the original code.";
    });
  });

  /* -----------------------------------------------------------------------
     2. Names → objects
     Each step: hi = highlighted code line, frames = [[label, [[name, objId], …]], …],
     objs = {id: text}, changed = ids/names to highlight, out = printed output, note.
     ----------------------------------------------------------------------- */
  var PRESETS = {
    alias: {
      code: ["a = [1, 2]", "b = a", "b.append(3)", "print(a)", "c = list(a)", "c.append(4)", "print(a, c)"],
      steps: [
        { hi: 0, frames: [["Global names", [["a", "L1"]]]], objs: { L1: "[1, 2]" }, changed: ["a", "L1"],
          note: "Python builds a list <b>object</b>, then binds the <b>name</b> <code>a</code> to it." },
        { hi: 1, frames: [["Global names", [["a", "L1"], ["b", "L1"]]]], objs: { L1: "[1, 2]" }, changed: ["b"],
          note: "<code>b = a</code> copies the <b>arrow</b>, not the list: two names, one object." },
        { hi: 2, frames: [["Global names", [["a", "L1"], ["b", "L1"]]]], objs: { L1: "[1, 2, 3]" }, changed: ["L1"],
          note: "Mutating the list through <code>b</code> changes the one and only list…" },
        { hi: 3, frames: [["Global names", [["a", "L1"], ["b", "L1"]]]], objs: { L1: "[1, 2, 3]" }, changed: [], out: "[1, 2, 3]",
          note: "…so <code>a</code> sees the change too. This is <b>aliasing</b>." },
        { hi: 4, frames: [["Global names", [["a", "L1"], ["b", "L1"], ["c", "L2"]]]], objs: { L1: "[1, 2, 3]", L2: "[1, 2, 3]" }, changed: ["c", "L2"], out: "[1, 2, 3]",
          note: "<code>list(a)</code> builds a <b>new</b> list with the same items (a shallow copy)." },
        { hi: 5, frames: [["Global names", [["a", "L1"], ["b", "L1"], ["c", "L2"]]]], objs: { L1: "[1, 2, 3]", L2: "[1, 2, 3, 4]" }, changed: ["L2"], out: "[1, 2, 3]",
          note: "Now changing <code>c</code> leaves <code>a</code> alone." },
        { hi: 6, frames: [["Global names", [["a", "L1"], ["b", "L1"], ["c", "L2"]]]], objs: { L1: "[1, 2, 3]", L2: "[1, 2, 3, 4]" }, changed: [], out: "[1, 2, 3]\n[1, 2, 3] [1, 2, 3, 4]",
          note: "Check it: <code>a is b</code> → <b>True</b>, <code>a is c</code> → <b>False</b>, <code>a == c</code> → <b>False</b>." }
      ]
    },
    rebind: {
      code: ["x = 10", "y = x", "y = y + 1", "print(x, y)", "s = \"hi\"", "t = s", "t += \"!\"", "print(s, t)"],
      steps: [
        { hi: 0, frames: [["Global names", [["x", "I10"]]]], objs: { I10: "10" }, changed: ["x", "I10"],
          note: "Even a number is an object; <code>x</code> refers to it." },
        { hi: 1, frames: [["Global names", [["x", "I10"], ["y", "I10"]]]], objs: { I10: "10" }, changed: ["y"],
          note: "Again two names, one object. Is that dangerous here?" },
        { hi: 2, frames: [["Global names", [["x", "I10"], ["y", "I11"]]]], objs: { I10: "10", I11: "11" }, changed: ["y", "I11"],
          note: "No: an int is <b>immutable</b>. <code>y + 1</code> makes a <b>new</b> object and <code>=</code> moves only <code>y</code>'s arrow." },
        { hi: 3, frames: [["Global names", [["x", "I10"], ["y", "I11"]]]], objs: { I10: "10", I11: "11" }, changed: [], out: "10 11",
          note: "<code>x</code> is untouched." },
        { hi: 5, frames: [["Global names", [["x", "I10"], ["y", "I11"], ["s", "S1"], ["t", "S1"]]]], objs: { I10: "10", I11: "11", S1: "'hi'" }, changed: ["s", "t", "S1"], out: "10 11",
          note: "Strings are immutable too." },
        { hi: 6, frames: [["Global names", [["x", "I10"], ["y", "I11"], ["s", "S1"], ["t", "S2"]]]], objs: { I10: "10", I11: "11", S1: "'hi'", S2: "'hi!'" }, changed: ["t", "S2"], out: "10 11",
          note: "<code>t += \"!\"</code> on a string builds a new string and rebinds <code>t</code>." },
        { hi: 7, frames: [["Global names", [["x", "I10"], ["y", "I11"], ["s", "S1"], ["t", "S2"]]]], objs: { I10: "10", I11: "11", S1: "'hi'", S2: "'hi!'" }, changed: [], out: "10 11\nhi hi!",
          note: "Rule: <b>mutating</b> changes an object everyone shares; <b>rebinding</b> moves one name." }
      ]
    },
    func: {
      code: ["def add_bonus(scores, bonus):", "    scores.append(bonus)", "    bonus = 0", "", "mine = [80, 70]", "extra = 5", "add_bonus(mine, extra)", "print(mine, extra)"],
      steps: [
        { hi: 0, frames: [["Global names", [["add_bonus", "F"]]]], objs: { F: "function add_bonus" }, changed: ["add_bonus", "F"],
          note: "<code>def</code> creates a function object and binds its name." },
        { hi: 4, frames: [["Global names", [["add_bonus", "F"], ["mine", "L"]]]], objs: { F: "function add_bonus", L: "[80, 70]" }, changed: ["mine", "L"], note: "" },
        { hi: 5, frames: [["Global names", [["add_bonus", "F"], ["mine", "L"], ["extra", "I5"]]]], objs: { F: "function add_bonus", L: "[80, 70]", I5: "5" }, changed: ["extra", "I5"], note: "" },
        { hi: 6, frames: [["Global names", [["add_bonus", "F"], ["mine", "L"], ["extra", "I5"]]], ["add_bonus() call", [["scores", "L"], ["bonus", "I5"]]]],
          objs: { F: "function add_bonus", L: "[80, 70]", I5: "5" }, changed: ["scores", "bonus"],
          note: "A call binds the parameters to the <b>same objects</b> the arguments refer to. Nothing is copied." },
        { hi: 1, frames: [["Global names", [["add_bonus", "F"], ["mine", "L"], ["extra", "I5"]]], ["add_bonus() call", [["scores", "L"], ["bonus", "I5"]]]],
          objs: { F: "function add_bonus", L: "[80, 70, 5]", I5: "5" }, changed: ["L"],
          note: "Mutating through <code>scores</code> changes the caller's list." },
        { hi: 2, frames: [["Global names", [["add_bonus", "F"], ["mine", "L"], ["extra", "I5"]]], ["add_bonus() call", [["scores", "L"], ["bonus", "I0"]]]],
          objs: { F: "function add_bonus", L: "[80, 70, 5]", I5: "5", I0: "0" }, changed: ["bonus", "I0"],
          note: "Rebinding <code>bonus</code> moves only the local arrow; <code>extra</code> still refers to 5." },
        { hi: 7, frames: [["Global names", [["add_bonus", "F"], ["mine", "L"], ["extra", "I5"]]]],
          objs: { F: "function add_bonus", L: "[80, 70, 5]", I5: "5" }, changed: [], out: "[80, 70, 5] 5",
          note: "A function can <b>mutate</b> its arguments but cannot <b>rebind</b> the caller's names." }
      ]
    },
    "default": {
      code: ["def enrol(name, roster=[]):", "    roster.append(name)", "    return roster", "", "a = enrol(\"Ann\")", "b = enrol(\"Ben\")", "print(a, b)", "print(a is b)"],
      steps: [
        { hi: 0, frames: [["Global names", [["enrol", "F"]]], ["kept on the function", [["default roster", "D"]]]],
          objs: { F: "function enrol", D: "[]" }, changed: ["D", "default roster"],
          note: "The default <code>[]</code> is created <b>once</b>, when <code>def</code> runs, and kept on the function." },
        { hi: 1, frames: [["Global names", [["enrol", "F"]]], ["kept on the function", [["default roster", "D"]]], ["enrol(\"Ann\")", [["name", "S1"], ["roster", "D"]]]],
          objs: { F: "function enrol", D: "['Ann']", S1: "'Ann'" }, changed: ["roster", "D"],
          note: "First call: <code>roster</code> refers to that one default list, which now holds 'Ann'." },
        { hi: 4, frames: [["Global names", [["enrol", "F"], ["a", "D"]]], ["kept on the function", [["default roster", "D"]]]],
          objs: { F: "function enrol", D: "['Ann']" }, changed: ["a"],
          note: "It returns that same list, so <code>a</code> refers to it." },
        { hi: 1, frames: [["Global names", [["enrol", "F"], ["a", "D"]]], ["kept on the function", [["default roster", "D"]]], ["enrol(\"Ben\")", [["name", "S2"], ["roster", "D"]]]],
          objs: { F: "function enrol", D: "['Ann', 'Ben']", S2: "'Ben'" }, changed: ["D"],
          note: "Second call: the <b>same</b> default list again! Ben is added to Ann's list." },
        { hi: 6, frames: [["Global names", [["enrol", "F"], ["a", "D"], ["b", "D"]]], ["kept on the function", [["default roster", "D"]]]],
          objs: { F: "function enrol", D: "['Ann', 'Ben']" }, changed: ["b"], out: "['Ann', 'Ben'] ['Ann', 'Ben']\nTrue",
          note: "Fix: write <code>roster=None</code>, then <code>if roster is None: roster = []</code> inside the function." }
      ]
    },
    /* ---- Chapter 2: what self is bound to ---- */
    self: {
      code: ["class Account:", "    def __init__(self, name, balance):", "        self.name = name", "        self.balance = balance", "",
             "    def deposit(self, amount):", "        self.balance = self.balance + amount", "",
             "joe = Account(\"Joe\", 100)", "joe.deposit(50)", "print(joe.balance)"],
      steps: [
        { hi: 0, frames: [["Global names", [["Account", "C"]]]], objs: { C: "class Account\n__init__  deposit" }, changed: ["Account", "C"],
          note: "<code>class</code> builds a <b>class object</b> that holds the methods, and binds the name <code>Account</code> to it. No account exists yet." },
        { hi: 8, frames: [["Global names", [["Account", "C"]]], ["__init__ call", [["self", "O"], ["name", "S"], ["balance", "I100"]]]],
          objs: { C: "class Account\n__init__  deposit", O: "Account object\n(no attributes yet)", S: "'Joe'", I100: "100" }, changed: ["self", "O"],
          note: "<code>Account(\"Joe\", 100)</code> first makes a <b>new, empty</b> object, then calls <code>__init__</code> with <code>self</code> bound to it." },
        { hi: 2, frames: [["Global names", [["Account", "C"]]], ["__init__ call", [["self", "O"], ["name", "S"], ["balance", "I100"]]]],
          objs: { C: "class Account\n__init__  deposit", O: "Account object\nname = 'Joe'", S: "'Joe'", I100: "100" }, changed: ["O"],
          note: "<code>self.name = name</code> stores an <b>attribute</b> on the object that <code>self</code> refers to. The local <code>name</code> will vanish; the attribute stays." },
        { hi: 3, frames: [["Global names", [["Account", "C"]]], ["__init__ call", [["self", "O"], ["name", "S"], ["balance", "I100"]]]],
          objs: { C: "class Account\n__init__  deposit", O: "Account object\nname = 'Joe'\nbalance = 100", S: "'Joe'", I100: "100" }, changed: ["O"],
          note: "After <code>__init__</code> the object holds its whole state. (We draw small values inside the box to keep the picture readable.)" },
        { hi: 8, frames: [["Global names", [["Account", "C"], ["joe", "O"]]]],
          objs: { C: "class Account\n__init__  deposit", O: "Account object\nname = 'Joe'\nbalance = 100" }, changed: ["joe"],
          note: "The call ends, so <code>self</code> is gone. <code>Account(...)</code> returns the new object and <code>joe</code> refers to it: <code>self</code> and <code>joe</code> were two names for <b>one</b> object." },
        { hi: 9, frames: [["Global names", [["Account", "C"], ["joe", "O"]]], ["deposit call", [["self", "O"], ["amount", "I50"]]]],
          objs: { C: "class Account\n__init__  deposit", O: "Account object\nname = 'Joe'\nbalance = 100", I50: "50" }, changed: ["self", "amount"],
          note: "<code>joe.deposit(50)</code> runs <code>Account.deposit(joe, 50)</code>: Python passes the object <b>before the dot</b> as <code>self</code>." },
        { hi: 6, frames: [["Global names", [["Account", "C"], ["joe", "O"]]], ["deposit call", [["self", "O"], ["amount", "I50"]]]],
          objs: { C: "class Account\n__init__  deposit", O: "Account object\nname = 'Joe'\nbalance = 150", I50: "50" }, changed: ["O"],
          note: "The method changes <b>joe's</b> balance, because that is the object <code>self</code> refers to." },
        { hi: 10, frames: [["Global names", [["Account", "C"], ["joe", "O"]]]],
          objs: { C: "class Account\n__init__  deposit", O: "Account object\nname = 'Joe'\nbalance = 150" }, changed: [], out: "150",
          note: "<code>self</code> is not magic: it is the first parameter, a name for <b>whichever object</b> the method was called on." }
      ]
    },
    /* ---- Chapter 2: two instances, one class ---- */
    two: {
      code: ["class Account:", "    bank = \"CU Bank\"       # shared", "    def __init__(self, name):", "        self.name = name   # its own",
             "        self.history = []", "", "joe = Account(\"Joe\")", "mary = Account(\"Mary\")", "joe.history.append(\"+50\")", "print(joe.history, mary.history)", "print(joe.bank, mary.bank)"],
      steps: [
        { hi: 0, frames: [["Global names", [["Account", "C"]]]], objs: { C: "class Account\nbank = 'CU Bank'\n__init__" }, changed: ["Account", "C"],
          note: "A <b>class attribute</b> (<code>bank</code>) lives once, on the class object." },
        { hi: 6, frames: [["Global names", [["Account", "C"], ["joe", "J"]]]], objs: { C: "class Account\nbank = 'CU Bank'\n__init__", J: "Account object\nname = 'Joe'\nhistory = []" }, changed: ["joe", "J"],
          note: "Each call to <code>__init__</code> runs <code>self.history = []</code> again, so joe gets a list of his own." },
        { hi: 7, frames: [["Global names", [["Account", "C"], ["joe", "J"], ["mary", "M"]]]], objs: { C: "class Account\nbank = 'CU Bank'\n__init__", J: "Account object\nname = 'Joe'\nhistory = []", M: "Account object\nname = 'Mary'\nhistory = []" }, changed: ["mary", "M"],
          note: "A <b>second instance</b>: same class, separate state. Equal lists, but two different objects." },
        { hi: 8, frames: [["Global names", [["Account", "C"], ["joe", "J"], ["mary", "M"]]]], objs: { C: "class Account\nbank = 'CU Bank'\n__init__", J: "Account object\nname = 'Joe'\nhistory = ['+50']", M: "Account object\nname = 'Mary'\nhistory = []" }, changed: ["J"],
          note: "Changing joe's list leaves mary's alone." },
        { hi: 9, frames: [["Global names", [["Account", "C"], ["joe", "J"], ["mary", "M"]]]], objs: { C: "class Account\nbank = 'CU Bank'\n__init__", J: "Account object\nname = 'Joe'\nhistory = ['+50']", M: "Account object\nname = 'Mary'\nhistory = []" }, changed: [], out: "['+50'] []",
          note: "Instances are <b>independent</b>: this is what v3's doubled globals could not give us cheaply." },
        { hi: 10, frames: [["Global names", [["Account", "C"], ["joe", "J"], ["mary", "M"]]]], objs: { C: "class Account\nbank = 'CU Bank'\n__init__", J: "Account object\nname = 'Joe'\nhistory = ['+50']", M: "Account object\nname = 'Mary'\nhistory = []" }, changed: ["C"], out: "['+50'] []\nCU Bank CU Bank",
          note: "<code>joe.bank</code>: not on the object, so Python looks on the <b>class</b>. Lookup order: instance first, then class." }
      ]
    },
    /* ---- Chapter 2: the shared class-attribute pitfall ---- */
    shared: {
      code: ["class Member:", "    loans = []         # on the class!", "    def __init__(self, name):", "        self.name = name", "",
             "ann = Member(\"Ann\")", "ben = Member(\"Ben\")", "ann.loans.append(\"Dune\")", "print(ben.loans)", "print(ann.loans is ben.loans)"],
      steps: [
        { hi: 1, frames: [["Global names", [["Member", "C"]]]], objs: { C: "class Member\nloans = []\n__init__" }, changed: ["Member", "C"],
          note: "The list is created <b>once</b>, when the <code>class</code> statement runs (the same trap as Ch1's mutable default)." },
        { hi: 6, frames: [["Global names", [["Member", "C"], ["ann", "A"], ["ben", "B"]]]], objs: { C: "class Member\nloans = []\n__init__", A: "Member object\nname = 'Ann'", B: "Member object\nname = 'Ben'" }, changed: ["ann", "ben", "A", "B"],
          note: "Neither object has its own <code>loans</code> attribute." },
        { hi: 7, frames: [["Global names", [["Member", "C"], ["ann", "A"], ["ben", "B"]]]], objs: { C: "class Member\nloans = ['Dune']\n__init__", A: "Member object\nname = 'Ann'", B: "Member object\nname = 'Ben'" }, changed: ["C"],
          note: "<code>ann.loans</code> is found on the class, and <code>.append</code> <b>mutates</b> the one shared list." },
        { hi: 8, frames: [["Global names", [["Member", "C"], ["ann", "A"], ["ben", "B"]]]], objs: { C: "class Member\nloans = ['Dune']\n__init__", A: "Member object\nname = 'Ann'", B: "Member object\nname = 'Ben'" }, changed: [], out: "['Dune']",
          note: "Ben has \"borrowed\" Ann's book." },
        { hi: 9, frames: [["Global names", [["Member", "C"], ["ann", "A"], ["ben", "B"]]]], objs: { C: "class Member\nloans = ['Dune']\n__init__", A: "Member object\nname = 'Ann'", B: "Member object\nname = 'Ben'" }, changed: [], out: "['Dune']\nTrue",
          note: "Fix: create per-object state <b>inside</b> <code>__init__</code>: <code>self.loans = []</code>. Lab 2's hidden tests check exactly this." }
      ]
    }
  };

  /* ---- Chapter 4: a property that returns the internal list leaks it ---- */
  PRESETS.leak = {
    code: ["club = Club(\"Chess\", max_members=2)", "club.add_member(\"Ann\")", "names = club.members", "names.append(\"Mallory\")", "names.append(\"Eve\")", "print(club.members)", "print(len(club.members))"],
    steps: [
      { hi: 0, frames: [["Global names", [["club", "C"]]], ["inside club", [["_max_members", "I2"], ["_members", "L"]]]],
        objs: { C: "Club 'Chess'", I2: "2", L: "[]" }, changed: ["club", "C", "_members", "L"],
        note: "The club <b>owns</b> its list: only <code>add_member</code> should ever change it." },
      { hi: 1, frames: [["Global names", [["club", "C"]]], ["inside club", [["_max_members", "I2"], ["_members", "L"]]]],
        objs: { C: "Club 'Chess'", I2: "2", L: "['Ann']" }, changed: ["L"],
        note: "<code>add_member</code> checks the limit (0 &lt; 2), then appends." },
      { hi: 2, frames: [["Global names", [["club", "C"], ["names", "L"]]], ["inside club", [["_max_members", "I2"], ["_members", "L"]]]],
        objs: { C: "Club 'Chess'", I2: "2", L: "['Ann']" }, changed: ["names"],
        note: "The property returns <code>self._members</code>: the <b>list itself</b>. Now the client holds an alias." },
      { hi: 3, frames: [["Global names", [["club", "C"], ["names", "L"]]], ["inside club", [["_max_members", "I2"], ["_members", "L"]]]],
        objs: { C: "Club 'Chess'", I2: "2", L: "['Ann', 'Mallory']" }, changed: ["L"],
        note: "Mallory joins without calling <code>add_member</code>: no check runs." },
      { hi: 4, frames: [["Global names", [["club", "C"], ["names", "L"]]], ["inside club", [["_max_members", "I2"], ["_members", "L"]]]],
        objs: { C: "Club 'Chess'", I2: "2", L: "['Ann', 'Mallory', 'Eve']" }, changed: ["L"],
        note: "Three members in a club of two. The <b>invariant</b> is broken, and no line inside <code>Club</code> did it." },
      { hi: 6, frames: [["Global names", [["club", "C"], ["names", "L"]]], ["inside club", [["_max_members", "I2"], ["_members", "L"]]]],
        objs: { C: "Club 'Chess'", I2: "2", L: "['Ann', 'Mallory', 'Eve']" }, changed: [], out: "['Ann', 'Mallory', 'Eve']\n3",
        note: "Fix: <code>return tuple(self._members)</code>, a read-only snapshot. Then <code>names.append</code> raises <code>AttributeError</code>." }
    ]
  };

  /* ---- Chapter 5: reference counts, and class vs instance variables ----
     Extra step fields used here: refs = ids that get a "refs N" label (N = arrows in),
     dim = ids drawn faded although something refers to them, tags = {id: label}. */
  PRESETS.refcount = {
    code: ["s1 = Square(5)", "s2 = s1", "shapes = [s1]", "del s1", "s2 = None", "shapes.clear()", "", "a = Square(7)", "a.me = a", "del a", "gc.collect()"],
    steps: [
      { hi: 0, frames: [["Global names", [["s1", "Q5"]]]], objs: { Q5: "Square(5)" }, changed: ["s1", "Q5"],
        note: "Python builds the object, then binds <code>s1</code> to it. One reference: the count is <b>1</b>." },
      { hi: 1, frames: [["Global names", [["s1", "Q5"], ["s2", "Q5"]]]], objs: { Q5: "Square(5)" }, changed: ["s2"],
        note: "<code>s2 = s1</code> adds a second arrow, not a second square. Count <b>2</b>." },
      { hi: 2, frames: [["Global names", [["s1", "Q5"], ["s2", "Q5"], ["shapes", "L"]]], ["inside the list", [["[0]", "Q5"]]]], objs: { Q5: "Square(5)", L: "list" }, changed: ["shapes", "[0]", "L"],
        note: "A list slot is a reference too. Count <b>3</b>: <code>sys.getrefcount(s1) - 1</code> says 3." },
      { hi: 3, frames: [["Global names", [["s2", "Q5"], ["shapes", "L"]]], ["inside the list", [["[0]", "Q5"]]]], objs: { Q5: "Square(5)", L: "list" }, changed: [],
        note: "<code>del s1</code> deletes a <b>name</b>, never an object. Count <b>2</b>." },
      { hi: 4, frames: [["Global names", [["s2", "N"], ["shapes", "L"]]], ["inside the list", [["[0]", "Q5"]]]], objs: { Q5: "Square(5)", L: "list", N: "None" }, changed: ["s2", "N"],
        note: "Rebinding <code>s2</code> moves its arrow away. Count <b>1</b>: only the list still holds the square." },
      { hi: 5, frames: [["Global names", [["s2", "N"], ["shapes", "L"]]], ["inside the list", []]], objs: { Q5: "Square(5)", L: "list", N: "None" }, changed: ["L", "Q5"],
        note: "Count <b>0</b>: CPython frees the square <b>at once</b>, on this line. That is when its <code>__del__</code> prints." },
      { hi: 7, frames: [["Global names", [["s2", "N"], ["shapes", "L"], ["a", "Q7"]]], ["inside the list", []]], objs: { L: "list", N: "None", Q7: "Square(7)" }, changed: ["a", "Q7"],
        note: "A new square, count <b>1</b>." },
      { hi: 8, frames: [["Global names", [["s2", "N"], ["shapes", "L"], ["a", "Q7"]]], ["inside the list", []], ["inside Square(7)", [["me", "Q7"]]]], objs: { L: "list", N: "None", Q7: "Square(7)" }, changed: ["me", "Q7"],
        note: "<code>a.me = a</code>: the object now refers to itself. Count <b>2</b>." },
      { hi: 9, frames: [["Global names", [["s2", "N"], ["shapes", "L"]]], ["inside the list", []], ["inside Square(7)", [["me", "Q7"]]]], objs: { L: "list", N: "None", Q7: "Square(7)" }, changed: ["Q7"],
        dim: ["Q7"], tags: { Q7: "refs 1, but unreachable" },
        note: "No name can reach it, yet its count is <b>1</b>, not 0. Reference counting alone never frees a <b>cycle</b>." },
      { hi: 10, frames: [["Global names", [["s2", "N"], ["shapes", "L"]]], ["inside the list", []]], objs: { L: "list", N: "None", Q7: "Square(7)" }, changed: [],
        tags: { Q7: "freed by the cycle collector" },
        note: "The cycle collector (<code>gc</code>) finds groups of objects that nothing outside can reach, and frees them. It also runs by itself every so often." }
    ]
  };
  PRESETS.refcount.steps.forEach(function (s) { s.refs = ["Q5", "Q7"]; });

  PRESETS.classvar = {
    code: ["class Counter:", "    created = 0", "    def __init__(self):", "        Counter.created += 1", "        self.clicks = 0", "", "a, b = Counter(), Counter()", "a.clicks += 1", "a.created = 99", "print(Counter.created, a.created, b.created)"],
    steps: [
      { hi: 1, frames: [["Global names", [["Counter", "C"]]], ["inside class Counter", [["created", "I0"]]]], objs: { C: "class Counter", I0: "0" }, changed: ["Counter", "C", "created", "I0"],
        note: "The class body runs <b>once</b>. <code>created</code> lives on the class, so there is exactly one of it." },
      { hi: 6, frames: [["Global names", [["Counter", "C"], ["a", "A"], ["b", "B"]]], ["inside class Counter", [["created", "I2"]]], ["inside a", [["clicks", "Z"]]], ["inside b", [["clicks", "Z"]]]],
        objs: { C: "class Counter", I2: "2", A: "Counter object a", B: "Counter object b", Z: "0" }, changed: ["a", "b", "A", "B", "I2"],
        note: "<code>__init__</code> ran twice: <code>Counter.created</code> is now 2, and each object got its <b>own</b> <code>clicks</code>." },
      { hi: 7, frames: [["Global names", [["Counter", "C"], ["a", "A"], ["b", "B"]]], ["inside class Counter", [["created", "I2"]]], ["inside a", [["clicks", "I1"]]], ["inside b", [["clicks", "Z"]]]],
        objs: { C: "class Counter", I2: "2", A: "Counter object a", B: "Counter object b", Z: "0", I1: "1" }, changed: ["I1"],
        note: "<code>a.clicks += 1</code> rebinds <b>a's own</b> <code>clicks</code>. <code>b</code> is untouched." },
      { hi: 8, frames: [["Global names", [["Counter", "C"], ["a", "A"], ["b", "B"]]], ["inside class Counter", [["created", "I2"]]], ["inside a", [["clicks", "I1"], ["created", "I99"]]], ["inside b", [["clicks", "Z"]]]],
        objs: { C: "class Counter", I2: "2", A: "Counter object a", B: "Counter object b", Z: "0", I1: "1", I99: "99" }, changed: ["I99"],
        note: "Careful: assigning <b>through an instance</b> makes a new attribute on <code>a</code>. It hides <code>Counter.created</code> for <code>a</code>; it does not change it." },
      { hi: 9, frames: [["Global names", [["Counter", "C"], ["a", "A"], ["b", "B"]]], ["inside class Counter", [["created", "I2"]]], ["inside a", [["clicks", "I1"], ["created", "I99"]]], ["inside b", [["clicks", "Z"]]]],
        objs: { C: "class Counter", I2: "2", A: "Counter object a", B: "Counter object b", Z: "0", I1: "1", I99: "99" }, changed: [], out: "2 99 2",
        note: "Reading <code>obj.attr</code> looks in the object first, then in its class, then in the base classes: the same search as a method call." }
    ]
  };

  var SVG_W = 640;
  function drawNames(svg, step, order) {
    var html = "";
    var changed = {};
    (step.changed || []).forEach(function (k) { changed[k] = true; });
    var y = 16, varPos = [];
    step.frames.forEach(function (fr, fi) {
      html += '<text x="16" y="' + (y + 13) + '" font-size="13" font-weight="700" fill="#5F6368" letter-spacing="1">' + esc(fr[0].toUpperCase()) + "</text>";
      y += 22;
      var nameW = 0;
      fr[1].forEach(function (v) { nameW = Math.max(nameW, v[0].length); });
      fr[1].forEach(function (v) {
        var w = Math.max(70, 20 + nameW * 9.6);
        var hot = changed[v[0]];
        html += '<rect x="16" y="' + y + '" width="' + w + '" height="30" rx="6" fill="' + (hot ? "#FCE4EC" : "#EEF4FE") + '" stroke="' + (hot ? "#E0006C" : "#AECBFA") + '" stroke-width="1.5"/>';
        html += '<text x="' + (16 + w / 2) + '" y="' + (y + 20) + '" text-anchor="middle" font-family="Menlo, Consolas, monospace" font-size="15" font-weight="700" fill="#202124">' + esc(v[0]) + "</text>";
        varPos.push({ x: 16 + w, y: y + 15, obj: v[1], hot: hot });
        y += 38;
      });
      y += fi < step.frames.length - 1 ? 10 : 0;
    });
    var leftH = y;
    // objects, in a fixed order for the whole preset so they never jump around
    var oy = 16 + 22, objPos = {}, objX = 320;
    var referenced = {};
    varPos.forEach(function (v) { referenced[v.obj] = true; });
    order.forEach(function (id) {
      if (!(id in step.objs)) return;
      // "Header\nattr = 1\nattr = 2" draws an object box with a bold header and one attribute per line
      var rows = step.objs[id].split("\n"), longest = 0;
      rows.forEach(function (r) { longest = Math.max(longest, r.length); });
      var w = Math.max(64, 22 + longest * 9.2), h = 34 + (rows.length - 1) * 21, hot = changed[id];
      var garbage = !referenced[id];
      var faded = garbage || (step.dim && step.dim.indexOf(id) >= 0);
      html += '<g opacity="' + (faded ? 0.45 : 1) + '"><rect x="' + objX + '" y="' + oy + '" width="' + w + '" height="' + h + '" rx="8" fill="' + (hot ? "#FCE4EC" : "#FFFFFF") +
        '" stroke="' + (hot ? "#E0006C" : "#1A2B4C") + '" stroke-width="' + (hot ? 2.2 : 1.4) + '"' + (faded ? ' stroke-dasharray="5 4"' : "") + "/>";
      if (rows.length === 1) {
        html += '<text x="' + (objX + w / 2) + '" y="' + (oy + 22) + '" text-anchor="middle" font-family="Menlo, Consolas, monospace" font-size="15" fill="#202124">' + esc(rows[0]) + "</text></g>";
      } else {
        html += '<text x="' + (objX + 11) + '" y="' + (oy + 22) + '" font-family="Menlo, Consolas, monospace" font-size="15" font-weight="700" fill="#1A2B4C">' + esc(rows[0]) + "</text>";
        html += '<line x1="' + objX + '" y1="' + (oy + 31) + '" x2="' + (objX + w) + '" y2="' + (oy + 31) + '" stroke="#D0D7E2"/>';
        rows.slice(1).forEach(function (r, j) {
          html += '<text x="' + (objX + 11) + '" y="' + (oy + 49 + j * 21) + '" font-family="Menlo, Consolas, monospace" font-size="15" fill="#202124">' + esc(r) + "</text>";
        });
        html += "</g>";
      }
      // label to the right: a custom tag (Ch5), a reference count (Ch5), or "garbage"
      var nrefs = 0;
      varPos.forEach(function (v) { if (v.obj === id) nrefs++; });
      var tag = step.tags && step.tags[id], counted = false;
      if (tag === undefined && step.refs && step.refs.indexOf(id) >= 0) { tag = "refs " + nrefs + (nrefs ? "" : " → freed now"); counted = true; }
      if (tag === undefined && garbage) tag = "no names left → garbage";
      if (tag) html += '<text x="' + (objX + w + 10) + '" y="' + (oy + 22) + '" font-size="' + (counted ? 15 : 13) + '"' + (counted ? ' font-weight="700"' : "") +
        ' fill="' + (counted && nrefs ? "#E0006C" : "#5F6368") + '">' + esc(tag) + "</text>";
      objPos[id] = oy + (rows.length === 1 ? 17 : 16);
      oy += h + 12;
    });
    // arrows: name → object
    varPos.forEach(function (v) {
      if (!(v.obj in objPos)) return;
      var x1 = v.x + 2, y1 = v.y, x2 = objX - 4, y2 = objPos[v.obj], mx = (x1 + x2) / 2;
      var col = v.hot ? "#E0006C" : "#1A2B4C";
      html += '<path d="M' + x1 + "," + y1 + " C" + mx + "," + y1 + " " + mx + "," + y2 + " " + x2 + "," + y2 + '" fill="none" stroke="' + col + '" stroke-width="' + (v.hot ? 2.4 : 1.6) + '" marker-end="url(#' + (v.hot ? "ahot" : "a") + ')"/>';
    });
    var H = Math.max(leftH, oy) + 8;
    svg.setAttribute("viewBox", "0 0 " + SVG_W + " " + H);
    svg.innerHTML =
      '<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#1A2B4C"/></marker>' +
      '<marker id="ahot" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#E0006C"/></marker></defs>' +
      '<text x="' + objX + '" y="29" font-size="13" font-weight="700" fill="#5F6368" letter-spacing="1">OBJECTS</text>' + html;
  }

  document.querySelectorAll('.demo[data-demo="names"]').forEach(function (d) {
    var p = PRESETS[d.getAttribute("data-preset") || "alias"];
    if (!p) return;
    var order = [];
    p.steps.forEach(function (s) { Object.keys(s.objs).forEach(function (k) { if (order.indexOf(k) < 0) order.push(k); }); });
    d.innerHTML =
      '<div class="demo-names">' +
      '<div class="side"><pre class="code sm">' + p.code.map(function (l, i) { return '<span class="ln" data-i="' + i + '">' + (esc(l) || " ") + "</span>"; }).join("\n") + "</pre>" +
      '<div class="ctrls"><button type="button" class="back">◀ Back</button><button type="button" class="fwd on">Next line ▶</button><button type="button" class="restart">Restart</button>' +
      '<span class="hint stepno"></span></div>' +
      '<pre class="run-out out"></pre></div>' +
      '<div class="side"><svg xmlns="http://www.w3.org/2000/svg"></svg><div class="note"></div></div></div>';
    var svg = d.querySelector("svg"), note = d.querySelector(".note"), out = d.querySelector(".out"), stepno = d.querySelector(".stepno");
    var lines = d.querySelectorAll(".ln");
    var k = -1;
    function show() {
      lines.forEach(function (ln) { ln.classList.remove("hi"); });
      if (k < 0) {
        svg.setAttribute("viewBox", "0 0 " + SVG_W + " 120");
        svg.innerHTML = '<text x="' + SVG_W / 2 + '" y="66" text-anchor="middle" font-size="17" fill="#5F6368">Press “Next line” to run the program one line at a time.</text>';
        note.innerHTML = "Predict first: what will each <code>print</code> show?";
        out.textContent = "";
        stepno.textContent = "";
        return;
      }
      var s = p.steps[k];
      lines[s.hi].classList.add("hi");
      drawNames(svg, s, order);
      note.innerHTML = s.note || "";
      out.textContent = s.out ? "output\n" + s.out : "";
      stepno.textContent = "step " + (k + 1) + " / " + p.steps.length;
    }
    d.querySelector(".fwd").addEventListener("click", function (e) { e.stopPropagation(); if (k < p.steps.length - 1) { k++; show(); } });
    d.querySelector(".back").addEventListener("click", function (e) { e.stopPropagation(); if (k > -1) { k--; show(); } });
    d.querySelector(".restart").addEventListener("click", function (e) { e.stopPropagation(); k = -1; show(); });
    window.addEventListener("beforeprint", function () { k = p.steps.length - 1; show(); });
    show();
  });

  /* -----------------------------------------------------------------------
     3. Code-smell spotter
     ----------------------------------------------------------------------- */
  document.querySelectorAll('.demo[data-demo="smells"]').forEach(function (d) {
    var marks = Array.prototype.slice.call(d.querySelectorAll("span.sm"));
    marks.forEach(function (m) {
      var tag = document.createElement("span");
      tag.className = "tag";
      tag.textContent = m.getAttribute("data-smell");
      m.appendChild(tag);
    });
    var ctrls = document.createElement("div");
    ctrls.className = "ctrls";
    ctrls.innerHTML = '<span class="ctrl">Found <output class="cnt">0</output> of ' + marks.length + " smells</span>" +
      '<button type="button" class="all">Reveal all</button><button type="button" class="none">Hide all</button>' +
      '<span class="hint">Click a line you would not want to maintain.</span>';
    d.appendChild(ctrls);
    var cnt = ctrls.querySelector(".cnt");
    var update = function () { cnt.textContent = d.querySelectorAll("span.sm.found").length; };
    marks.forEach(function (m) {
      m.addEventListener("click", function (e) { e.stopPropagation(); m.classList.toggle("found"); update(); });
    });
    ctrls.querySelector(".all").addEventListener("click", function (e) { e.stopPropagation(); marks.forEach(function (m) { m.classList.add("found"); }); update(); });
    ctrls.querySelector(".none").addEventListener("click", function (e) { e.stopPropagation(); marks.forEach(function (m) { m.classList.remove("found"); }); update(); });
    window.addEventListener("beforeprint", function () { marks.forEach(function (m) { m.classList.add("found"); }); update(); });
  });

  /* -----------------------------------------------------------------------
     4. Representation swap
     <div class="demo" data-demo="swap"><script type="application/json">{
        versions: [{label, code (highlighted HTML), note}],
        clients: [{code, group}],
        results: [[{ok, text}, … one per client], … one per version] }</script></div>
     Each button swaps the class's representation; the table keeps one column per
     version tried so far, so you see which client lines survive each change.
     The results are real: the build script runs every client line on every version.
     ----------------------------------------------------------------------- */
  document.querySelectorAll('.demo[data-demo="swap"]').forEach(function (d) {
    var src = d.querySelector('script[type="application/json"]');
    if (!src) return;
    var data = JSON.parse(src.textContent);
    var V = data.versions, C = data.clients, R = data.results;
    var head = "<tr><th>Client code</th>" + V.map(function (v, i) { return '<th class="vcol" data-v="' + i + '">' + esc(v.label) + "</th>"; }).join("") + "</tr>";
    var rows = C.map(function (c, ci) {
      var group = (ci === 0 || C[ci - 1].group !== c.group) ? '<tr class="grp"><td colspan="' + (V.length + 1) + '">' + esc(c.group) + "</td></tr>" : "";
      return group + "<tr><td><code>" + esc(c.code) + "</code></td>" + V.map(function (v, vi) {
        var r = R[vi][ci], cut = r.ok ? -1 : r.text.indexOf(": ");
        // errors: the type always, the message only in the current version's column
        var txt = cut < 0 ? esc(r.text) : esc(r.text.slice(0, cut)) + '<span class="msg">: ' + esc(r.text.slice(cut + 2)) + "</span>";
        return '<td class="vcol ' + (r.ok ? "ok" : "bad") + '" data-v="' + vi + '" title="' + esc(r.text) + '"><b>' + (r.ok ? "✓" : "✗") + "</b> <span>" + txt + "</span></td>";
      }).join("") + "</tr>";
    }).join("");
    d.innerHTML =
      '<div class="swap">' +
      '<div class="side"><div class="ctrls">' + V.map(function (v, i) { return '<button type="button" data-v="' + i + '">' + esc(v.label) + "</button>"; }).join("") + "</div>" +
      '<div class="impl"></div></div>' +
      '<div class="side"><table class="swap-t">' + head + rows + "</table>" +
      '<div class="note"></div></div></div>';
    var impl = d.querySelector(".impl"), note = d.querySelector(".note");
    var btns = d.querySelectorAll(".ctrls button"), cols = d.querySelectorAll(".vcol");
    var seen = 0;
    function show(k) {
      seen = Math.max(seen, k);
      btns.forEach(function (b, i) { b.classList.toggle("on", i === k); });
      cols.forEach(function (c) {
        var v = +c.getAttribute("data-v");
        c.classList.toggle("hidden", v > seen);
        c.classList.toggle("cur", v === k);
      });
      impl.innerHTML = V[k].code;
      note.innerHTML = V[k].note;
    }
    btns.forEach(function (b) {
      b.addEventListener("click", function (e) { e.stopPropagation(); show(+b.getAttribute("data-v")); });
    });
    window.addEventListener("beforeprint", function () { show(V.length - 1); });
    show(0);
  });
  /* -----------------------------------------------------------------------
     4. Exception flow: the call stack while an exception travels up it.
     stack = [[function, locals, line, guard, state]] oldest first; state: "" | raise | caught
     ----------------------------------------------------------------------- */
  var RAISE_PRESETS = {
    bills: {
      code: ["class InsufficientFunds(Exception):", "    pass", "", "def withdraw(balance, amount):", "    if amount > balance:",
        "        raise InsufficientFunds(f\"{balance} < {amount}\")", "    return balance - amount", "",
        "def pay_bill(balance, bill):", "    try:", "        return withdraw(balance, bill)", "    finally:",
        "        print(\"log: bill\", bill)", "", "def month_end(balance):", "    balance = pay_bill(balance, 700)",
        "    return pay_bill(balance, 500)", "", "try:", "    month_end(1000)", "except InsufficientFunds as e:", "    print(\"Sorry:\", e)"],
      steps: (function () {
        var M = ["&lt;module&gt;", "", 19, "try … except InsufficientFunds", ""];
        var fr = function (f, l, line, g, st) { return [f, l, line, g || "", st || ""]; };
        var me1 = fr("month_end", "balance = 1000", 15), me2 = fr("month_end", "balance = 300", 16);
        return [
          { hi: 19, stack: [M], note: "The module calls <code>month_end(1000)</code> inside a <b>try</b> block." },
          { hi: 15, stack: [M, me1], note: "Each call <b>pushes a frame</b> on the call stack: the function's own local names and where it is." },
          { hi: 10, stack: [M, me1, fr("pay_bill", "balance = 1000, bill = 700", 10, "try … finally")], note: "<code>pay_bill</code> calls <code>withdraw</code> inside <b>try … finally</b>." },
          { hi: 4, stack: [M, me1, fr("pay_bill", "balance = 1000, bill = 700", 10, "try … finally"), fr("withdraw", "balance = 1000, amount = 700", 4)], note: "Is 700 &gt; 1000? No." },
          { hi: 6, stack: [M, me1, fr("pay_bill", "balance = 1000, bill = 700", 10, "try … finally"), fr("withdraw", "balance = 1000, amount = 700", 6)], note: "<code>withdraw</code> returns 300 and its frame is <b>popped</b>." },
          { hi: 12, stack: [M, me1, fr("pay_bill", "balance = 1000, bill = 700", 12, "try … finally")], out: "log: bill 700", note: "On the way out, <b>finally</b> runs, then <code>pay_bill</code> returns 300." },
          { hi: 16, stack: [M, me2], out: "log: bill 700", note: "Back in <code>month_end</code>: <code>balance</code> is now 300. Second bill: 500." },
          { hi: 4, stack: [M, me2, fr("pay_bill", "balance = 300, bill = 500", 10, "try … finally"), fr("withdraw", "balance = 300, amount = 500", 4)], out: "log: bill 700", note: "Is 500 &gt; 300? <b>Yes.</b>" },
          { hi: 5, stack: [M, me2, fr("pay_bill", "balance = 300, bill = 500", 10, "try … finally"), fr("withdraw", "balance = 300, amount = 500", 5, "", "raise")], exc: "InsufficientFunds('300 &lt; 500')", out: "log: bill 700",
            note: "<code>raise</code> creates an exception object and <b>stops</b> <code>withdraw</code> on this line. There is no return value." },
          { hi: 10, stack: [M, me2, fr("pay_bill", "balance = 300, bill = 500", 10, "try … finally", "raise")], exc: "InsufficientFunds('300 &lt; 500')", out: "log: bill 700",
            note: "<code>withdraw</code> has no <code>try</code>, so its frame is thrown away. The exception lands on line 10 of <code>pay_bill</code>." },
          { hi: 12, stack: [M, me2, fr("pay_bill", "balance = 300, bill = 500", 12, "try … finally", "raise")], exc: "InsufficientFunds('300 &lt; 500')", out: "log: bill 700\nlog: bill 500",
            note: "No <code>except</code> here, but <b>finally runs anyway</b>, with the exception still in flight. Then it carries on up." },
          { hi: 16, stack: [M, fr("month_end", "balance = 300", 16, "", "raise")], exc: "InsufficientFunds('300 &lt; 500')", out: "log: bill 700\nlog: bill 500",
            note: "<code>month_end</code> has no <code>try</code>: line 16 never finishes and its <code>return</code> never happens." },
          { hi: 20, stack: [["&lt;module&gt;", "", 20, "try … except InsufficientFunds", "caught"]], exc: "InsufficientFunds('300 &lt; 500')", out: "log: bill 700\nlog: bill 500",
            note: "Walking down the stack, the <b>first matching except</b> handles it. <code>e</code> is the exception object." },
          { hi: 21, stack: [["&lt;module&gt;", "e = InsufficientFunds(...)", 21, "", ""]], out: "log: bill 700\nlog: bill 500\nSorry: 300 &lt; 500",
            note: "Handled: the program goes on after the try statement. Without it, Python prints a traceback listing these four frames, <b>oldest first</b>." }
        ];
      })()
    }
  };

  document.querySelectorAll('.demo[data-demo="raise"]').forEach(function (d) {
    var p = RAISE_PRESETS[d.getAttribute("data-preset") || "bills"];
    if (!p) return;
    d.innerHTML =
      '<div class="demo-raise">' +
      '<div class="side"><pre class="code xs">' + p.code.map(function (l, i) { return '<span class="ln" data-i="' + i + '">' + (esc(l) || " ") + "</span>"; }).join("\n") + "</pre>" +
      '<div class="ctrls"><button type="button" class="back">◀ Back</button><button type="button" class="fwd on">Next step ▶</button><button type="button" class="restart">Restart</button>' +
      '<span class="hint stepno"></span></div></div>' +
      '<div class="side"><div class="stack-head"><span>CALL STACK</span><span class="hint">newest on top</span></div><div class="exc"></div><div class="stack"></div>' +
      '<div class="note"></div><pre class="run-out out"></pre></div></div>';
    var lines = d.querySelectorAll(".ln"), stackEl = d.querySelector(".stack"), excEl = d.querySelector(".exc"),
      note = d.querySelector(".note"), out = d.querySelector(".out"), stepno = d.querySelector(".stepno");
    var k = -1;
    function show() {
      lines.forEach(function (ln) { ln.classList.remove("hi", "hot"); });
      if (k < 0) {
        stackEl.innerHTML = '<div class="frame empty">Press “Next step” to run the program.</div>';
        excEl.innerHTML = ""; excEl.className = "exc";
        note.innerHTML = "Predict first: what does this program print, and in what order?";
        out.textContent = ""; stepno.textContent = "";
        return;
      }
      var s = p.steps[k];
      lines[s.hi].classList.add(s.exc ? "hot" : "hi");
      stackEl.innerHTML = s.stack.slice().reverse().map(function (f) {
        return '<div class="frame ' + f[4] + '"><div class="fn"><b>' + f[0] + "</b><span>line " + (f[2] + 1) + "</span></div>" +
          (f[1] ? '<div class="loc">' + f[1] + "</div>" : "") +
          (f[3] ? '<div class="guard">' + f[3] + "</div>" : "") +
          (f[4] === "raise" ? '<div class="flag">exception here: no handler, frame will be removed</div>' : "") +
          (f[4] === "caught" ? '<div class="flag">caught by except</div>' : "") + "</div>";
      }).join("");
      excEl.className = "exc" + (s.exc ? " on" : "");
      excEl.innerHTML = s.exc ? "EXCEPTION IN FLIGHT · <code>" + s.exc + "</code>" : "";
      note.innerHTML = s.note || "";
      out.innerHTML = s.out ? "output\n" + s.out : "";
      stepno.textContent = "step " + (k + 1) + " / " + p.steps.length;
    }
    d.querySelector(".fwd").addEventListener("click", function (e) { e.stopPropagation(); if (k < p.steps.length - 1) { k++; show(); } });
    d.querySelector(".back").addEventListener("click", function (e) { e.stopPropagation(); if (k > -1) { k--; show(); } });
    d.querySelector(".restart").addEventListener("click", function (e) { e.stopPropagation(); k = -1; show(); });
    window.addEventListener("beforeprint", function () { k = d.hasAttribute("data-print-step") ? parseInt(d.getAttribute("data-print-step"), 10) - 1 : p.steps.length - 1; show(); });
    show();
  });

  /* -----------------------------------------------------------------------
     5. Test runner: a small pytest stand-in on Pyodide
     ----------------------------------------------------------------------- */
  var MINI_PYTEST = [
    "import sys, types, inspect, re, ast, linecache, traceback, json",
    "class _Raises:",
    "    def __init__(self, exc, match=None):",
    "        self.expected, self.match, self.value = exc, match, None",
    "    def __enter__(self):",
    "        return self",
    "    def __exit__(self, et, ev, tb):",
    "        if et is None:",
    "            raise AssertionError(f'DID NOT RAISE {self.expected.__name__}')",
    "        if not issubclass(et, self.expected):",
    "            return False",
    "        if self.match and not re.search(self.match, str(ev)):",
    "            raise AssertionError(f'Regex {self.match!r} does not match {str(ev)!r}')",
    "        self.value = ev",
    "        return True",
    "class _Mark:",
    "    def parametrize(self, names, values):",
    "        def deco(fn):",
    "            fn._params = ([n.strip() for n in names.split(',')], list(values))",
    "            return fn",
    "        return deco",
    "def _fixture(fn):",
    "    fn._fixture = True",
    "    return fn",
    "_pt = types.ModuleType('pytest')",
    "_pt.raises = lambda exc, match=None: _Raises(exc, match)",
    "_pt.fixture = _fixture",
    "_pt.mark = _Mark()",
    "sys.modules['pytest'] = _pt",
    "_OPS = {ast.Eq: '==', ast.NotEq: '!=', ast.Lt: '<', ast.LtE: '<=', ast.Gt: '>', ast.GtE: '>=', ast.Is: 'is', ast.IsNot: 'is not', ast.In: 'in', ast.NotIn: 'not in'}",
    "def _load(name, src):",
    "    fn = name + '.py'",
    "    linecache.cache[fn] = (len(src), None, src.splitlines(True), fn)",
    "    mod = types.ModuleType(name)",
    "    mod.__file__ = fn",
    "    sys.modules[name] = mod",
    "    exec(compile(src, fn, 'exec'), mod.__dict__)",
    "    return mod",
    "def _explain(e, files):",
    "    if isinstance(e, SyntaxError):",
    "        return f'{e.filename}:{e.lineno}: SyntaxError: {e.msg}'",
    "    t, last = e.__traceback__, None",
    "    while t:",
    "        if t.tb_frame.f_code.co_filename in files:",
    "            last = t",
    "        t = t.tb_next",
    "    where, line = '', ''",
    "    if last:",
    "        where = f'{last.tb_frame.f_code.co_filename}:{last.tb_lineno}: '",
    "        line = linecache.getline(last.tb_frame.f_code.co_filename, last.tb_lineno).strip()",
    "    if not isinstance(e, AssertionError):",
    "        return f'{where}{type(e).__name__}: {e}'",
    "    if str(e):",
    "        return where + str(e)",
    "    msg = line",
    "    try:",
    "        node = ast.parse(line).body[0]",
    "        c = node.test",
    "        if isinstance(c, ast.Compare) and len(c.ops) == 1:",
    "            env = dict(last.tb_frame.f_globals)",
    "            env.update(last.tb_frame.f_locals)",
    "            ev = lambda n: eval(compile(ast.Expression(n), '<assert>', 'eval'), env)",
    "            msg = f'assert {ev(c.left)!r} {_OPS.get(type(c.ops[0]), \"?\")} {ev(c.comparators[0])!r}'",
    "    except Exception:",
    "        pass",
    "    return where + msg",
    "def _run(name, mod_src, test_src):",
    "    files = {name + '.py', 'test_' + name + '.py'}",
    "    for k in (name, 'test_' + name):",
    "        sys.modules.pop(k, None)",
    "    try:",
    "        _load(name, mod_src)",
    "        tests = _load('test_' + name, test_src)",
    "    except BaseException as e:",
    "        return json.dumps({'error': _explain(e, files)})",
    "    ns = tests.__dict__",
    "    fixtures = {k: v for k, v in ns.items() if getattr(v, '_fixture', False)}",
    "    def call(fn, given):",
    "        args = {}",
    "        for p in inspect.signature(fn).parameters:",
    "            if p in given:",
    "                args[p] = given[p]",
    "            elif p in fixtures:",
    "                args[p] = call(fixtures[p], {})",
    "            else:",
    "                raise LookupError(f\"fixture '{p}' not found\")",
    "        return fn(**args)",
    "    results = []",
    "    for tname, fn in list(ns.items()):",
    "        if not (tname.startswith('test_') and inspect.isfunction(fn)):",
    "            continue",
    "        cases = [({}, tname)]",
    "        if hasattr(fn, '_params'):",
    "            names, values = fn._params",
    "            cases = []",
    "            for v in values:",
    "                v = tuple(v) if len(names) > 1 else (v,)",
    "                cases.append((dict(zip(names, v)), tname + '[' + '-'.join(str(x) for x in v) + ']'))",
    "        for given, label in cases:",
    "            try:",
    "                call(fn, given)",
    "                results.append([label, True, ''])",
    "            except Exception as e:",
    "                results.append([label, False, _explain(e, files)])",
    "    return json.dumps({'results': results})"
  ].join("\n");

  document.querySelectorAll('.demo[data-demo="pytest"]').forEach(function (d) {
    var setupEl = d.querySelector('[data-role="setup"]'), impl = d.querySelector('pre[data-role="impl"]'), tests = d.querySelector('pre[data-role="tests"]');
    if (!impl || !tests) return;
    var modName = d.getAttribute("data-module") || "account";
    var setup = setupEl ? setupEl.textContent.replace(/^\n+/, "") : "";
    var origImpl = impl.innerHTML, origTests = tests.innerHTML;
    [impl, tests].forEach(function (pre) { pre.setAttribute("contenteditable", "true"); pre.setAttribute("spellcheck", "false"); });
    var grid = document.createElement("div");
    grid.className = "pyt-grid";
    var left = document.createElement("div"), right = document.createElement("div");
    left.className = "side"; right.className = "side";
    d.insertBefore(grid, d.firstChild);
    grid.appendChild(left); grid.appendChild(right);
    var t1 = document.createElement("div"); t1.className = "code-title"; t1.innerHTML = '<span class="pill yellow">' + modName + ".py</span> you edit this";
    var t2 = document.createElement("div"); t2.className = "code-title"; t2.innerHTML = '<span class="pill blue">test_' + modName + ".py</span>";
    left.appendChild(t1); left.appendChild(impl);
    var bar = document.createElement("div");
    bar.className = "run-bar";
    bar.innerHTML = '<button type="button" class="run">▶ Run tests</button><button type="button" class="ghost reset">Reset</button><span class="status"></span>';
    left.appendChild(bar);
    var panel = document.createElement("div");
    panel.className = "pyt-panel";
    left.appendChild(panel);
    right.appendChild(t2); right.appendChild(tests);

    function names() {
      var out = [], re = /def\s+(test_\w+)/g, m, src = tests.innerText;
      while ((m = re.exec(src))) out.push(m[1]);
      return out;
    }
    function idle(msg) {
      panel.className = "pyt-panel";
      panel.innerHTML = '<div class="sum">' + (msg || names().length + " tests collected, not run yet") + "</div>" +
        names().map(function (n) { return '<div class="row"><span class="dot">○</span><code>' + esc(n) + "</code></div>"; }).join("");
    }
    idle();
    var runBtn = bar.querySelector(".run"), status = bar.querySelector(".status");
    runBtn.addEventListener("click", function (e) {
      e.stopPropagation();
      runBtn.disabled = true;
      status.textContent = pyReady ? "Running…" : "Loading Python (about 10 s the first time)…";
      queue = queue.then(loadPython).then(function (py) {
        py.setStdout({ batched: function () {} });
        py.setStderr({ batched: function () {} });
        var ns = py.globals.get("dict")();
        py.runPython(MINI_PYTEST, { globals: ns });
        ns.set("MOD_SRC", setup + "\n" + impl.innerText);
        ns.set("TEST_SRC", tests.innerText);
        var res = JSON.parse(py.runPython("_run(" + JSON.stringify(modName) + ", MOD_SRC, TEST_SRC)", { globals: ns }));
        ns.destroy();
        if (res.error) {
          panel.className = "pyt-panel red";
          panel.innerHTML = '<div class="sum">error while loading the files</div><div class="msg">' + esc(res.error) + "</div>";
        } else {
          var bad = res.results.filter(function (r) { return !r[1]; }).length, good = res.results.length - bad;
          panel.className = "pyt-panel " + (bad ? "red" : "green");
          panel.innerHTML = '<div class="sum">' + (bad ? bad + " failed, " : "") + good + " passed</div>" +
            res.results.map(function (r) {
              return '<div class="row ' + (r[1] ? "ok" : "bad") + '"><span class="dot">' + (r[1] ? "✓" : "✗") + "</span><code>" + esc(r[0]) + "</code></div>" +
                (r[1] ? "" : '<div class="msg">' + esc(r[2]) + "</div>");
            }).join("");
        }
        runBtn.disabled = false;
        status.textContent = "Edit either file and run again.";
      }).catch(function (err) {
        status.textContent = err.message;
        runBtn.disabled = false;
      });
    });
    bar.querySelector(".reset").addEventListener("click", function (e) {
      e.stopPropagation();
      impl.innerHTML = origImpl; tests.innerHTML = origTests;
      idle(); status.textContent = "Back to the original code.";
    });
  });

  /* -----------------------------------------------------------------------
     Method dispatch (Ch5): <div class="demo" data-demo="dispatch" data-preset="pets|shapes"></div>
     For obj.m(), Python searches type(obj), then its base classes in order (the MRO),
     and runs the first m it finds. Each "Next" shows one class being searched.
     Preset: code lines; classes {name: {base, methods ("m*" = abstract), x, y}};
     objects [{id, label, cls, y}]; calls [{hi, obj, m, out, note}]. The steps are derived.
     ----------------------------------------------------------------------- */
  var DISPATCH = {
    pets: {
      code: ["class Dog:", "    def speak(self): ...  # Rex says woof", "class Cat:", "    def speak(self): ...  # Tom says meow",
        "class Robot:", "    def speak(self): return \"beep boop\"", "", "for thing in [Dog(\"Rex\"), Cat(\"Tom\"),", "              Robot()]:", "    print(thing.speak())"],
      classes: {
        Dog: { base: null, methods: ["__init__", "speak"], x: 330, y: 40 },
        Cat: { base: null, methods: ["__init__", "speak"], x: 330, y: 150 },
        Robot: { base: null, methods: ["speak"], x: 330, y: 260 }
      },
      objects: [{ id: "rex", label: "Dog('Rex')", cls: "Dog", y: 50 }, { id: "tom", label: "Cat('Tom')", cls: "Cat", y: 160 }, { id: "robot", label: "Robot()", cls: "Robot", y: 262 }],
      calls: [
        { hi: 9, obj: "rex", m: "speak", out: "Rex says woof", note: "1st time round: <code>thing</code> is the Dog, so the search starts at <code>type(thing)</code> = Dog." },
        { hi: 9, obj: "tom", m: "speak", out: "Tom says meow", note: "2nd time: the <b>same line</b> of code, but <code>type(thing)</code> is now Cat." },
        { hi: 9, obj: "robot", m: "speak", out: "beep boop", note: "3rd time: a Robot is not a pet and shares no base class. It has <code>speak</code>, and that is all the loop needs (duck typing)." }
      ]
    },
    shapes: {
      code: ["class Shape(ABC):", "    def describe(self):", "        a = self.area()", "        return f\"{self.label()}: area {a:.2f}\"",
        "", "for s in [Circle(1), Square(2)]:", "    print(s.describe())"],
      classes: {
        Shape: { base: null, methods: ["describe", "area*", "perimeter*", "label*"], x: 300, y: 36 },
        Circle: { base: "Shape", methods: ["__init__", "area", "perimeter", "label"], x: 220, y: 210 },
        Rectangle: { base: "Shape", methods: ["__init__", "area", "perimeter", "label"], x: 440, y: 210 },
        Square: { base: "Rectangle", methods: ["__init__", "label"], x: 440, y: 370 }
      },
      objects: [{ id: "c", label: "Circle(1)", cls: "Circle", y: 120 }, { id: "sq", label: "Square(2)", cls: "Square", y: 380 }],
      calls: [
        { hi: 6, obj: "c", m: "describe", note: "<code>s.describe()</code> with <code>s</code> = the circle: start at <code>type(s)</code> = Circle." },
        { hi: 2, obj: "c", m: "area", note: "Inside <code>Shape.describe</code>, <code>self</code> is still the circle, so <code>self.area()</code> starts a <b>new</b> search at Circle, not at Shape." },
        { hi: 3, obj: "c", m: "label", out: "circle r=1: area 3.14" },
        { hi: 6, obj: "sq", m: "describe", note: "Now <code>s</code> is the square." },
        { hi: 2, obj: "sq", m: "area", note: "<code>self.area()</code> starts at <code>type(self)</code> = Square. Square did not write <code>area</code>; it <b>inherits</b> Rectangle's." },
        { hi: 3, obj: "sq", m: "label", out: "square 2: area 4.00" }
      ]
    }
  };

  function dispatchSteps(p) {
    var steps = [], printed = "";
    p.calls.forEach(function (c) {
      var o = p.objects.filter(function (x) { return x.id === c.obj; })[0];
      var cls = o.cls, missed = [], pre = c.note ? c.note + " " : "";
      while (cls) {
        var spec = p.classes[cls];
        var has = spec.methods.some(function (m) { return m.replace("*", "") === c.m; });
        if (has) {
          if (c.out) printed += (printed ? "\n" : "") + c.out;   // prints accumulate
          steps.push({ hi: c.hi, obj: o.id, cls: cls, missed: missed.slice(), found: true, m: c.m, out: printed,
            note: pre + "Found <b>" + cls + "." + c.m + "</b>: it runs with <code>self</code> = <code>" + esc(o.label) + "</code>." });
          break;
        }
        steps.push({ hi: c.hi, obj: o.id, cls: cls, missed: missed.slice(), found: false, m: c.m, out: printed,
          note: pre + "<code>" + cls + "</code> has no <code>" + c.m + "</code> of its own, so Python looks in its base class, <code>" + spec.base + "</code>." });
        missed.push(cls);
        cls = spec.base;
        pre = "";
      }
    });
    return steps;
  }

  var MONO = ' font-family="Menlo, Consolas, monospace"';
  function drawDispatch(svg, p, s) {
    var W = 640, html = "", box = {}, bottom = 0, names = Object.keys(p.classes);
    names.forEach(function (name) {
      var c = p.classes[name], longest = name.length;
      c.methods.forEach(function (m) { longest = Math.max(longest, m.replace("*", "").length + (m.indexOf("*") >= 0 ? 11 : 2)); });
      var w = Math.max(124, 30 + longest * 8.5), h = 30 + c.methods.length * 22 + 6;
      box[name] = { x: c.x, y: c.y, w: w, h: h };
      bottom = Math.max(bottom, c.y + h);
    });
    // inheritance arrows, subclass → base, with UML's hollow triangle; pink once the search has moved along it
    names.forEach(function (name) {
      var base = p.classes[name].base;
      if (!base) return;
      var f = box[name], t = box[base], hot = s && s.missed.indexOf(name) >= 0;
      var x1 = f.x + f.w / 2, y1 = f.y, x2 = t.x + t.w / 2, y2 = t.y + t.h + 1, ym = (y1 + y2) / 2;
      html += '<path d="M' + x1 + "," + y1 + " L" + x1 + "," + ym + " L" + x2 + "," + ym + " L" + x2 + "," + y2 + '" fill="none" stroke="' + (hot ? "#E0006C" : "#1A2B4C") +
        '" stroke-width="' + (hot ? 2.6 : 1.4) + '" marker-end="url(#' + (hot ? "dp-inh-hot" : "dp-inh") + ')"/>';
    });
    names.forEach(function (name) {
      var c = p.classes[name], b = box[name];
      var cur = s && s.cls === name, miss = s && s.missed.indexOf(name) >= 0;
      html += '<rect x="' + b.x + '" y="' + b.y + '" width="' + b.w + '" height="' + b.h + '" rx="8" fill="' + (miss ? "#F1F3F4" : "#FFFFFF") + '"/>';
      html += '<path d="M' + b.x + "," + (b.y + 28) + " v-20 a8,8 0 0 1 8,-8 h" + (b.w - 16) + " a8,8 0 0 1 8,8 v20 z" + '" fill="' + (cur ? "#FCE4EC" : miss ? "#E8EAED" : "#EEF4FE") + '"/>';
      html += '<rect x="' + b.x + '" y="' + b.y + '" width="' + b.w + '" height="' + b.h + '" rx="8" fill="none" stroke="' + (cur ? "#E0006C" : "#1A2B4C") + '" stroke-width="' + (cur ? 2.6 : 1.4) + '"/>';
      html += '<line x1="' + b.x + '" y1="' + (b.y + 28) + '" x2="' + (b.x + b.w) + '" y2="' + (b.y + 28) + '" stroke="#D0D7E2"/>';
      html += '<text x="' + (b.x + 12) + '" y="' + (b.y + 19) + '" font-size="15" font-weight="700" fill="#1A2B4C">' + esc(name) + "</text>";
      if (cur && !s.found) html += '<text x="' + (b.x + b.w - 10) + '" y="' + (b.y + 19) + '" text-anchor="end" font-size="13" font-weight="700" fill="#E0006C">no ' + esc(s.m) + "</text>";
      if (miss) html += '<text x="' + (b.x + b.w - 10) + '" y="' + (b.y + 19) + '" text-anchor="end" font-size="14" font-weight="700" fill="#5F6368">✗</text>';
      c.methods.forEach(function (m, i) {
        var abs = m.indexOf("*") >= 0, nm = m.replace("*", ""), ry = b.y + 30 + i * 22;
        var hit = cur && s.found && nm === s.m;
        if (hit) html += '<rect x="' + (b.x + 4) + '" y="' + (ry + 1) + '" width="' + (b.w - 8) + '" height="20" rx="4" fill="#E0006C"/>';
        html += '<text x="' + (b.x + 12) + '" y="' + (ry + 16) + '"' + MONO + ' font-size="14" fill="' + (hit ? "#FFFFFF" : abs ? "#5F6368" : "#202124") + '"' +
          (abs ? ' font-style="italic"' : "") + (hit ? ' font-weight="700"' : "") + ">" + esc(nm) + "()" + (abs ? " abstract" : "") + "</text>";
      });
    });
    // objects, and an arrow from the current one to the class where the search starts
    var objW = 132, xs = 16;
    p.objects.forEach(function (o) {
      var hot = s && s.obj === o.id;
      html += '<rect x="' + xs + '" y="' + o.y + '" width="' + objW + '" height="34" rx="8" fill="' + (hot ? "#FCE4EC" : "#FFFFFF") + '" stroke="' + (hot ? "#E0006C" : "#1A2B4C") + '" stroke-width="' + (hot ? 2.2 : 1.4) + '"/>';
      html += '<text x="' + (xs + objW / 2) + '" y="' + (o.y + 22) + '" text-anchor="middle"' + MONO + ' font-size="14" fill="#202124">' + esc(o.label) + "</text>";
      if (hot) {
        var t = box[o.cls], x1 = xs + objW + 2, y1 = o.y + 17, x2 = t.x - 4, y2 = t.y + 14, mx = (x1 + x2) / 2;
        html += '<path d="M' + x1 + "," + y1 + " C" + mx + "," + y1 + " " + mx + "," + y2 + " " + x2 + "," + y2 + '" fill="none" stroke="#E0006C" stroke-width="2" stroke-dasharray="6 4" marker-end="url(#dp-a)"/>';
        html += '<text x="' + mx + '" y="' + (Math.min(y1, y2) + Math.abs(y2 - y1) / 2 - 8) + '" text-anchor="middle" font-size="13" font-weight="700" fill="#E0006C">type</text>';
      }
      bottom = Math.max(bottom, o.y + 34);
    });
    svg.setAttribute("viewBox", "0 0 " + W + " " + (bottom + 12));
    svg.innerHTML =
      '<defs><marker id="dp-a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#E0006C"/></marker>' +
      '<marker id="dp-inh" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="11" markerHeight="11" orient="auto"><path d="M1,1 L11,6 L1,11 z" fill="#FFFFFF" stroke="#1A2B4C" stroke-width="1.3"/></marker>' +
      '<marker id="dp-inh-hot" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="11" markerHeight="11" orient="auto"><path d="M1,1 L11,6 L1,11 z" fill="#FFFFFF" stroke="#E0006C" stroke-width="1.5"/></marker></defs>' +
      '<text x="16" y="22" font-size="13" font-weight="700" fill="#5F6368" letter-spacing="1">OBJECTS</text>' +
      '<text x="' + Math.min.apply(null, names.map(function (n) { return box[n].x; })) + '" y="22" font-size="13" font-weight="700" fill="#5F6368" letter-spacing="1">CLASSES</text>' + html;
  }

  document.querySelectorAll('.demo[data-demo="dispatch"]').forEach(function (d) {
    var p = DISPATCH[d.getAttribute("data-preset") || "shapes"];
    if (!p) return;
    var steps = dispatchSteps(p);
    d.innerHTML =
      '<div class="demo-names">' +
      '<div class="side"><pre class="code sm">' + p.code.map(function (l, i) { return '<span class="ln" data-i="' + i + '">' + (esc(l) || " ") + "</span>"; }).join("\n") + "</pre>" +
      '<div class="ctrls"><button type="button" class="back">◀ Back</button><button type="button" class="fwd on">Next step ▶</button><button type="button" class="restart">Restart</button>' +
      '<span class="hint stepno"></span></div>' +
      '<div class="note"></div><pre class="run-out out"></pre></div>' +
      '<div class="side"><svg xmlns="http://www.w3.org/2000/svg"></svg></div></div>';
    var svg = d.querySelector("svg"), note = d.querySelector(".note"), out = d.querySelector(".out"), stepno = d.querySelector(".stepno");
    var lines = d.querySelectorAll(".ln");
    var k = -1;
    function show() {
      lines.forEach(function (ln) { ln.classList.remove("hi"); });
      var s = k < 0 ? null : steps[k];
      drawDispatch(svg, p, s);
      if (!s) {
        note.innerHTML = "Predict first: for each call, <b>which class's method</b> runs?";
        out.textContent = "";
        stepno.textContent = "";
        return;
      }
      lines[s.hi].classList.add("hi");
      note.innerHTML = s.note;
      out.textContent = s.out ? "output\n" + s.out : "";
      stepno.textContent = "step " + (k + 1) + " / " + steps.length;
    }
    d.querySelector(".fwd").addEventListener("click", function (e) { e.stopPropagation(); if (k < steps.length - 1) { k++; show(); } });
    d.querySelector(".back").addEventListener("click", function (e) { e.stopPropagation(); if (k > -1) { k--; show(); } });
    d.querySelector(".restart").addEventListener("click", function (e) { e.stopPropagation(); k = -1; show(); });
    window.addEventListener("beforeprint", function () { k = steps.length - 1; show(); });
    show();
  });
  /* -----------------------------------------------------------------------
     Strategy swap (Ch6): <div class="demo" data-demo="strategy"></div>
     A goblin in a corridor of 12 cells has a "brain" object. The buttons run
     goblin.brain = Chase() / Patrol(3, 8) / Flee(); "Next turn" runs take_turn,
     whose code never changes. The active strategy class is highlighted.
     ----------------------------------------------------------------------- */
  var STRAT_CODE = [
    "class Chase:",
    "    def next_x(self, me, player):",
    "        return me + 1 if player > me else me - 1  # (or me)",
    "class Patrol:",
    "    def __init__(self, left, right): ...  # step = +1",
    "    def next_x(self, me, player):",
    "        if me + step is outside left..right: turn",
    "        return me + step",
    "class Flee:",
    "    def next_x(self, me, player):",
    "        return me - 1 if player > me else me + 1",
    "",
    "class Enemy:",
    "    def take_turn(self, player_x):          # never changes",
    "        self.x = self.brain.next_x(self.x, player_x)",
    "",
    "goblin.brain = Chase()"
  ];
  var STRAT_BLOCKS = { Chase: [0, 2], Patrol: [3, 7], Flee: [8, 10] };
  var STRAT_N = 12;
  function makeBrain(kind) {
    if (kind === "Chase") return { kind: kind, label: "Chase()", next: function (me, pl) { return pl > me ? me + 1 : pl < me ? me - 1 : me; } };
    if (kind === "Flee") return { kind: kind, label: "Flee()", next: function (me, pl) { return pl > me ? me - 1 : me + 1; } };
    var b = { kind: "Patrol", label: "Patrol(3, 8)", left: 3, right: 8, step: 1 };
    b.next = function (me) { if (!(b.left <= me + b.step && me + b.step <= b.right)) b.step = -b.step; return me + b.step; };
    return b;
  }
  document.querySelectorAll('.demo[data-demo="strategy"]').forEach(function (d) {
    d.innerHTML =
      '<div class="demo-strat">' +
      '<div class="side"><pre class="code xs">' + STRAT_CODE.map(function (l, i) { return '<span class="ln" data-i="' + i + '">' + (esc(l) || " ") + "</span>"; }).join("\n") + "</pre></div>" +
      '<div class="side">' +
      '<div class="ctrls"><span class="hint">goblin.brain =</span><button type="button" data-b="Chase">Chase()</button><button type="button" data-b="Patrol">Patrol(3, 8)</button><button type="button" data-b="Flee">Flee()</button></div>' +
      '<div class="corridor"></div>' +
      '<div class="ctrls"><button type="button" class="pl">◀ player</button><button type="button" class="pr">player ▶</button>' +
      '<button type="button" class="turn on">Next turn ▶</button><button type="button" class="auto">Auto</button><button type="button" class="reset">Reset</button></div>' +
      '<div class="note"></div><pre class="run-out out"></pre></div></div>';
    var lines = d.querySelectorAll(".ln"), cor = d.querySelector(".corridor"), note = d.querySelector(".note"), out = d.querySelector(".out");
    var last = lines[lines.length - 1];
    var st, timer = null;
    function reset() { st = { player: 2, x: 9, brain: makeBrain("Chase"), turn: 0, log: [], trail: [] }; }
    function draw() {
      var cells = "";
      for (var i = 0; i < STRAT_N; i++) {
        var cls = "cell", txt = "";
        if (st.brain.kind === "Patrol" && i >= st.brain.left && i <= st.brain.right) cls += " zone";
        if (st.trail.indexOf(i) >= 0) cls += " trail";
        if (i === st.x) { cls += " foe"; txt = "G"; }
        if (i === st.player) { cls += " me"; txt = i === st.x ? "@G" : "@"; }
        cells += '<div class="' + cls + '"><b>' + txt + "</b><small>" + i + "</small></div>";
      }
      cor.innerHTML = cells;
      lines.forEach(function (ln) { ln.classList.remove("hi"); ln.classList.remove("dim"); });
      var blk = STRAT_BLOCKS[st.brain.kind];
      Object.keys(STRAT_BLOCKS).forEach(function (k) {
        var b = STRAT_BLOCKS[k];
        for (var i = b[0]; i <= b[1]; i++) lines[i].classList.add(k === st.brain.kind ? "hi" : "dim");
      });
      last.textContent = "goblin.brain = " + st.brain.label;
      last.classList.add("hi");
      d.querySelectorAll("button[data-b]").forEach(function (b) { b.classList.toggle("on", b.getAttribute("data-b") === st.brain.kind); });
      out.textContent = st.log.length ? st.log.slice(-6).join("\n") : "";
    }
    function turn() {
      var from = st.x;
      st.trail = [from];
      st.x = Math.max(0, Math.min(STRAT_N - 1, st.brain.next(st.x, st.player)));
      st.turn++;
      st.log.push("turn " + st.turn + ": " + st.brain.label.padEnd(12) + " x " + from + " → " + st.x);
      note.innerHTML = "<code>take_turn</code> asked the goblin's brain, a <b>" + st.brain.kind + "</b>, for the next cell. The Enemy class did not change.";
      draw();
    }
    function stopAuto() { if (timer) { clearInterval(timer); timer = null; d.querySelector(".auto").classList.remove("on"); } }
    d.querySelectorAll("button[data-b]").forEach(function (b) {
      b.addEventListener("click", function (e) {
        e.stopPropagation();
        st.brain = makeBrain(b.getAttribute("data-b"));
        st.log.push("goblin.brain = " + st.brain.label);
        note.innerHTML = "Swapped the strategy <b>while the game runs</b>: one assignment, no <code>if</code>. Press Next turn.";
        draw();
      });
    });
    d.querySelector(".pl").addEventListener("click", function (e) { e.stopPropagation(); st.player = Math.max(0, st.player - 1); draw(); });
    d.querySelector(".pr").addEventListener("click", function (e) { e.stopPropagation(); st.player = Math.min(STRAT_N - 1, st.player + 1); draw(); });
    d.querySelector(".turn").addEventListener("click", function (e) { e.stopPropagation(); turn(); });
    d.querySelector(".auto").addEventListener("click", function (e) {
      e.stopPropagation();
      if (timer) { stopAuto(); return; }
      this.classList.add("on");
      timer = setInterval(turn, 650);
    });
    d.querySelector(".reset").addEventListener("click", function (e) {
      e.stopPropagation(); stopAuto(); reset();
      note.innerHTML = "The goblin <b>G</b> starts with <code>Chase()</code>. Predict where it goes, then press Next turn. Try each brain.";
      draw();
    });
    window.addEventListener("beforeprint", function () {
      stopAuto(); reset();
      turn(); turn();
      st.brain = makeBrain("Flee"); st.log.push("goblin.brain = Flee()");
      turn(); turn();
      note.innerHTML = "Two turns of <b>Chase</b>, then <code>goblin.brain = Flee()</code> and two turns of <b>Flee</b>: the same <code>take_turn</code> line each time.";
      draw();
    });
    reset();
    note.innerHTML = "The goblin <b>G</b> starts with <code>Chase()</code>. Predict where it goes, then press Next turn. Try each brain.";
    draw();
  });

  /* -----------------------------------------------------------------------
     Observer (Ch6): <div class="demo" data-demo="observer"></div>
     Score publishes "score" on an EventBus; each subscriber can be ticked
     (subscribe) or unticked (unsubscribe). score.add(10) calls the subscribed
     callbacks one after another, in the order they subscribed.
     ----------------------------------------------------------------------- */
  var OBS_SUBS = [
    { id: "hud", label: "Hud", cb: "hud.on_score", on: true, react: function (p) { return "HUD    score " + p; } },
    { id: "ding", label: "ding()", cb: "ding", on: true, react: function () { return "Sound  ♪ ding"; } },
    { id: "achv", label: "Achievements", cb: "achievements.on_score", on: true, react: function (p, s) { if (p >= 20 && !s.hunter) { s.hunter = true; return "Achv   ★ hunter"; } return null; } },
    { id: "net", label: "OnlineBoard", cb: "board.send", on: false, react: function (p) { return "Online POST score=" + p + " (Ch8)"; } }
  ];
  document.querySelectorAll('.demo[data-demo="observer"]').forEach(function (d) {
    var subs = OBS_SUBS.map(function (o) { return { id: o.id, label: o.label, cb: o.cb, on: o.on, react: o.react }; });
    var order = subs.filter(function (s) { return s.on; }).map(function (s) { return s.id; });   // subscription order
    var mem = {}, points = 0, busy = false, flash = null, log = [];
    d.innerHTML =
      '<div class="demo-obs">' +
      '<div class="side"><pre class="code xs subs-code"></pre>' +
      '<div class="ctrls"><button type="button" class="pub on">score.add(10) ▶</button><button type="button" class="reset">Reset</button></div>' +
      '<div class="note"></div></div>' +
      '<div class="side"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 620 330"></svg>' +
      '<pre class="run-out out"></pre></div></div>';
    var svg = d.querySelector("svg"), codeEl = d.querySelector(".subs-code"), note = d.querySelector(".note"), out = d.querySelector(".out");
    function byId(id) { return subs.filter(function (s) { return s.id === id; })[0]; }
    function drawCode() {
      var lines = order.map(function (id) { return '<span class="k">bus</span>.subscribe(<span class="s">"score"</span>, ' + esc(byId(id).cb) + ")"; });
      subs.forEach(function (s) { if (!s.on) lines.push('<span class="c"># ' + esc(s.cb) + " not subscribed</span>"); });
      lines.push("");
      lines.push('score.add(<span class="n">10</span>)          <span class="c"># Score\'s code: unchanged</span>');
      codeEl.innerHTML = lines.join("\n");
    }
    function draw() {
      var h = "", ys = [40, 115, 190, 265];
      h += '<defs><marker id="ob-a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#E0006C"/></marker>' +
        '<marker id="ob-g" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#9AA0A6"/></marker></defs>';
      // publisher and bus
      h += '<rect x="10" y="130" width="120" height="70" rx="10" fill="#FFFFFF" stroke="#1A2B4C" stroke-width="1.6"/>' +
        '<text x="70" y="158" text-anchor="middle" font-size="17" font-weight="700" fill="#1A2B4C">Score</text>' +
        '<text x="70" y="182" text-anchor="middle"' + MONO + ' font-size="14" fill="#5F6368">points=' + points + "</text>";
      h += '<path d="M132,165 L188,165" stroke="' + (flash ? "#E0006C" : "#1A2B4C") + '" stroke-width="2" marker-end="url(#' + (flash ? "ob-a" : "ob-g") + ')"/>' +
        '<text x="160" y="154" text-anchor="middle" font-size="12" fill="#5F6368">publish</text>';
      h += '<rect x="190" y="110" width="130" height="110" rx="10" fill="#FFF7D6" stroke="#1A2B4C" stroke-width="1.6"/>' +
        '<text x="255" y="140" text-anchor="middle" font-size="17" font-weight="700" fill="#1A2B4C">EventBus</text>' +
        '<text x="255" y="164" text-anchor="middle"' + MONO + ' font-size="13" fill="#5F6368">"score":</text>' +
        '<text x="255" y="184" text-anchor="middle"' + MONO + ' font-size="13" fill="#5F6368">' + order.length + " callback" + (order.length === 1 ? "" : "s") + "</text>";
      subs.forEach(function (s, i) {
        var y = ys[i], hot = flash === s.id, k = order.indexOf(s.id);
        h += '<path d="M322,165 C380,165 380,' + (y + 24) + " 438," + (y + 24) + '" fill="none" stroke="' + (hot ? "#E0006C" : s.on ? "#1A2B4C" : "#C4C7CC") +
          '" stroke-width="' + (hot ? 3 : 1.4) + '"' + (s.on ? "" : ' stroke-dasharray="5 5"') + ' marker-end="url(#' + (hot ? "ob-a" : "ob-g") + ')"/>';
        h += '<g class="sub" data-id="' + s.id + '" style="cursor:pointer">' +
          '<rect x="440" y="' + y + '" width="170" height="48" rx="9" fill="' + (hot ? "#FCE4EC" : s.on ? "#FFFFFF" : "#F1F3F4") + '" stroke="' + (hot ? "#E0006C" : s.on ? "#1A2B4C" : "#C4C7CC") + '" stroke-width="' + (hot ? 2.6 : 1.4) + '"/>' +
          '<text x="458" y="' + (y + 29) + '" font-size="18" fill="' + (s.on ? "#E0006C" : "#9AA0A6") + '">' + (s.on ? "☑" : "☐") + "</text>" +
          '<text x="482" y="' + (y + 22) + '" font-size="15" font-weight="700" fill="' + (s.on ? "#1A2B4C" : "#9AA0A6") + '">' + esc(s.label) + "</text>" +
          '<text x="482" y="' + (y + 39) + '" font-size="12" fill="#5F6368">' + (s.on ? "called " + (k + 1) + (k === 0 ? "st" : k === 1 ? "nd" : k === 2 ? "rd" : "th") : "not listening") + "</text></g>";
      });
      svg.innerHTML = h;
      svg.querySelectorAll(".sub").forEach(function (g) {
        g.addEventListener("click", function (e) {
          e.stopPropagation();
          if (busy) return;
          var s = byId(g.getAttribute("data-id"));
          s.on = !s.on;
          if (s.on) { order.push(s.id); note.innerHTML = "<code>bus.subscribe(\"score\", " + esc(s.cb) + ")</code>: a new listener, and <b>Score was not edited</b>."; }
          else { order.splice(order.indexOf(s.id), 1); note.innerHTML = "<code>bus.unsubscribe(\"score\", " + esc(s.cb) + ")</code>: it will not be called any more."; }
          drawCode(); draw();
        });
      });
      out.textContent = log.length ? log.slice(-9).join("\n") : "";
    }
    function publish(instant) {
      if (busy) return;
      points += 10;
      log.push("add(10)");
      var queue = order.slice(), i = 0;
      if (instant) {
        queue.forEach(function (id) { var r = byId(id).react(points, mem); if (r) log.push("  " + r); });
        flash = queue[queue.length - 1] || null; draw(); return;
      }
      busy = true;
      note.innerHTML = "<code>publish</code> loops over the callbacks <b>in the order they subscribed</b>.";
      (function next() {
        if (i >= queue.length) { flash = null; busy = false; draw(); return; }
        var s = byId(queue[i++]);
        flash = s.id;
        var r = s.react(points, mem);
        if (r) log.push("  " + r);
        draw();
        setTimeout(next, 520);
      })();
    }
    function reset() {
      subs.forEach(function (s, i) { s.on = OBS_SUBS[i].on; });
      order = subs.filter(function (s) { return s.on; }).map(function (s) { return s.id; });
      mem = {}; points = 0; flash = null; log = []; busy = false;
      note.innerHTML = "Click a listener to subscribe or unsubscribe it. Then press <code>score.add(10)</code>.";
      drawCode(); draw();
    }
    d.querySelector(".pub").addEventListener("click", function (e) { e.stopPropagation(); publish(false); });
    d.querySelector(".reset").addEventListener("click", function (e) { e.stopPropagation(); reset(); });
    window.addEventListener("beforeprint", function () {
      reset();
      publish(true);
      byId("ding").on = false; order.splice(order.indexOf("ding"), 1);
      byId("net").on = true; order.push("net");
      publish(true);
      flash = null;
      note.innerHTML = "After the first <code>add(10)</code>: <code>ding</code> unsubscribed, <code>board.send</code> subscribed. Score's code never changed.";
      drawCode(); draw();
    });
    reset();
  });
  /* -----------------------------------------------------------------------
     Event-loop timeline (Ch7): <div class="demo" data-demo="loop"></div>
     A simulated pygame loop at 30 fps. Each frame is drawn on a timeline as
     events | update | draw | idle (clock.tick sleeping). Buttons: press a key
     (queued until the next frame's event phase), slow draw (45 ms), movement
     per frame vs × dt, and "input()" which blocks the loop for 2 s.
     ----------------------------------------------------------------------- */
  var LOOP_CODE = [
    ["while running:", ""],
    ["    dt = clock.tick(30) / 1000   # sleep", "idle"],
    ["    for event in pygame.event.get():", "ev"],
    ["        handle(event)", "ev"],
    ["    ball.update(dt)              # move", "up"],
    ["    ball.draw(screen)            # draw", "dr"],
    ["    pygame.display.flip()", "dr"]
  ];
  var LOOP_COL = { ev: "#E0006C", up: "#1A2B4C", dr: "#009688", idle: "#DADCE0", block: "#F9A825" };
  function LoopSim() {
    this.W = 520; this.frames = []; this.queue = []; this.handled = [];
    this.next = 0; this.x = 40; this.vx = 1; this.color = "#E0006C";
    this.slow = false; this.useDt = true; this.blockReq = false; this.prevT0 = null;
  }
  LoopSim.prototype.frame = function (t0) {
    var f = { t0: t0, events: [] };
    var self = this;
    this.queue = this.queue.filter(function (q) { if (q.t <= t0) { f.events.push(q); return false; } return true; });
    f.ev = 1.5 + 1.5 * f.events.length;
    f.block = this.blockReq ? 2000 : 0; this.blockReq = false;
    f.up = 3 + f.block;
    f.dr = this.slow ? 45 : 8;
    var work = f.ev + f.up + f.dr;
    f.idle = Math.max(0, 1000 / 30 - work);
    var dt = this.prevT0 === null ? 1 / 30 : (t0 - this.prevT0) / 1000;
    this.prevT0 = t0;
    f.events.forEach(function (q) { self.color = self.color === "#E0006C" ? "#1A2B4C" : "#E0006C"; self.handled.push({ t: q.t, at: t0 + f.ev }); });
    var step = this.useDt ? 120 * dt : 4;
    this.x += this.vx * step;
    if (this.x > this.W - 16) { this.x = 2 * (this.W - 16) - this.x; this.vx = -1; }
    if (this.x < 16) { this.x = 32 - this.x; this.vx = 1; }
    f.x = this.x; f.color = this.color;
    f.shown = t0 + f.ev + f.up + f.dr;
    f.end = t0 + work + f.idle;
    this.frames.push(f);
    this.next = f.end;
  };
  LoopSim.prototype.advance = function (now) {
    if (now - this.next > 3000) { this.next = now - 50; this.prevT0 = null; }
    while (this.next <= now) this.frame(this.next);
    var keep = now - 4000;
    this.frames = this.frames.filter(function (f) { return f.end >= keep; });
    this.handled = this.handled.filter(function (h) { return h.at >= keep; });
  };
  document.querySelectorAll('.demo[data-demo="loop"]').forEach(function (d) {
    d.innerHTML =
      '<div class="demo-loop">' +
      '<div class="side"><pre class="code xs loop-code">' + LOOP_CODE.map(function (l) {
        return '<span class="ln"' + (l[1] ? ' style="border-left:6px solid ' + LOOP_COL[l[1]] + '"' : ' style="border-left:6px solid transparent"') + ">" + esc(l[0]) + "</span>";
      }).join("\n") + "</pre>" +
      '<div class="ctrls"><button type="button" class="key on">Press a key ⌨</button><button type="button" class="slow">Slow draw</button>' +
      '<button type="button" class="dt on">Move × dt</button><button type="button" class="block">Call input() ⏸</button><button type="button" class="pause">Pause</button></div>' +
      '<div class="note"></div></div>' +
      '<div class="side"><svg class="screen" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 520 120"></svg>' +
      '<svg class="tl" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 520 170"></svg>' +
      '<div class="stats"></div></div></div>';
    var sim = new LoopSim(), screen = d.querySelector(".screen"), tl = d.querySelector(".tl"), stats = d.querySelector(".stats"), note = d.querySelector(".note");
    var origin = performance.now(), paused = false, pausedAt = 0, offset = 0, raf = null, frozenNow = null;
    function now() { return frozenNow !== null ? frozenNow : paused ? pausedAt : performance.now() - origin - offset; }
    function render(t) {
      var shown = null;
      for (var i = sim.frames.length - 1; i >= 0; i--) if (sim.frames[i].shown <= t) { shown = sim.frames[i]; break; }
      var cur = sim.frames[sim.frames.length - 1];
      var blocked = cur && cur.block && t >= cur.t0 + cur.ev && t < cur.t0 + cur.ev + cur.up;
      var h = '<rect x="0" y="0" width="520" height="120" rx="10" fill="#F5F7FA" stroke="#D0D7E2"/>';
      if (shown) h += '<circle cx="' + shown.x.toFixed(1) + '" cy="62" r="16" fill="' + shown.color + '"/>';
      h += '<text x="12" y="22" font-size="13" fill="#5F6368">the game window (what the player sees)</text>';
      if (sim.queue.length) h += '<text x="508" y="22" text-anchor="end" font-size="13" font-weight="700" fill="#E0006C">' + sim.queue.length + " event" + (sim.queue.length > 1 ? "s" : "") + " waiting in the queue</text>";
      if (blocked && t - (cur.t0 + cur.ev) > 300) h += '<rect x="0" y="0" width="520" height="120" rx="10" fill="#FFFFFF" opacity=".55"/><text x="260" y="70" text-anchor="middle" font-size="20" font-weight="700" fill="#B26A00">(Not Responding) · input() is waiting</text>';
      screen.innerHTML = h;
      // timeline: the last 1.6 s
      var span = 1600, x0 = t - span, sx = 520 / span, g = "";
      g += '<rect x="0" y="0" width="520" height="170" rx="10" fill="#FFFFFF" stroke="#D0D7E2"/>';
      g += '<text x="10" y="18" font-size="12" fill="#5F6368">frames over the last 1.6 s (time →)</text>';
      sim.frames.forEach(function (f) {
        if (f.end < x0) return;
        var segs = [["ev", f.ev], ["up", f.up - f.block], ["block", f.block], ["dr", f.dr], ["idle", f.idle]], x = f.t0;
        segs.forEach(function (sg) {
          if (!sg[1]) return;
          var a = Math.max(x, x0), b = Math.min(x + sg[1], t);
          if (b > a) g += '<rect x="' + ((a - x0) * sx).toFixed(2) + '" y="34" width="' + Math.max(0.6, (b - a) * sx).toFixed(2) + '" height="54" fill="' + LOOP_COL[sg[0]] + '"/>';
          x += sg[1];
        });
        if (f.t0 >= x0) g += '<line x1="' + ((f.t0 - x0) * sx).toFixed(2) + '" y1="30" x2="' + ((f.t0 - x0) * sx).toFixed(2) + '" y2="92" stroke="#FFFFFF" stroke-width="1"/>';
        if (f.block && f.t0 + f.ev < t) {
          var bx = Math.max(f.t0 + f.ev, x0), bw = Math.min(f.t0 + f.ev + f.block, t) - bx;
          if (bw > 120) g += '<text x="' + ((bx - x0 + bw / 2) * sx).toFixed(1) + '" y="66" text-anchor="middle" font-size="14" font-weight="700" fill="#1A2B4C">input() blocks: no frames</text>';
        }
      });
      sim.queue.concat(sim.handled.map(function (hh) { return { t: hh.t, at: hh.at }; })).forEach(function (q) {
        if (q.t < x0) return;
        var qx = (q.t - x0) * sx;
        g += '<path d="M' + qx.toFixed(1) + ',100 l-6,10 h12 z" fill="#E0006C"/>';
        if (q.at && q.at <= t) {
          var ax = Math.max(0, (q.at - x0) * sx);
          g += '<path d="M' + qx.toFixed(1) + ',114 L' + qx.toFixed(1) + ',122 L' + ax.toFixed(1) + ',122 L' + ax.toFixed(1) + ',92" fill="none" stroke="#E0006C" stroke-width="1.4"/>';
          g += '<text x="' + Math.min(500, (qx + ax) / 2 + 4).toFixed(1) + '" y="138" text-anchor="middle" font-size="12" fill="#E0006C">' + Math.round(q.at - q.t) + " ms</text>";
        }
      });
      var lx = 10;
      [["ev", "events"], ["up", "update"], ["dr", "draw"], ["idle", "tick (sleep)"], ["block", "blocked"]].forEach(function (L) {
        g += '<rect x="' + lx + '" y="150" width="12" height="12" rx="2" fill="' + LOOP_COL[L[0]] + '"/><text x="' + (lx + 16) + '" y="160" font-size="12" fill="#5F6368">' + L[1] + "</text>";
        lx += 22 + L[1].length * 6.4;
      });
      g += '<path d="M' + (lx + 8) + ',152 l-5,9 h10 z" fill="#E0006C"/><text x="' + (lx + 16) + '" y="160" font-size="12" fill="#5F6368">key press → handled</text>';
      tl.innerHTML = g;
      var recent = sim.frames.filter(function (f) { return f.t0 > t - 1000 && f.t0 <= t; }).length;
      var lastH = sim.handled[sim.handled.length - 1];
      stats.innerHTML = "<b>" + recent + "</b> frames in the last second · drawing takes <b>" + (sim.slow ? 45 : 8) + " ms</b> · movement <b>" + (sim.useDt ? "120 px/s × dt" : "4 px per frame") + "</b>" +
        (lastH ? " · last key handled after <b>" + Math.round(lastH.at - lastH.t) + " ms</b>" : "");
    }
    function loop() {
      var t = now();
      sim.advance(t);
      render(t);
      raf = requestAnimationFrame(loop);
    }
    function btn(cls, fn) { d.querySelector(cls).addEventListener("click", function (e) { e.stopPropagation(); fn(this); }); }
    btn(".key", function () {
      sim.queue.push({ t: now() });
      note.innerHTML = "A <b>KEYDOWN</b> joins the event queue. Nothing happens until the next frame's <code>event.get()</code> takes it.";
    });
    btn(".slow", function (b) {
      sim.slow = !sim.slow; b.classList.toggle("on", sim.slow);
      note.innerHTML = sim.slow ? "Drawing now takes 45 ms, more than a 33 ms frame: the frame rate drops to about 18 fps. With <b>× dt</b> the ball keeps its speed; per frame, it slows down." : "Drawing is fast again: 30 fps, with idle time in every frame.";
    });
    btn(".dt", function (b) {
      sim.useDt = !sim.useDt; b.classList.toggle("on", sim.useDt); b.textContent = sim.useDt ? "Move × dt" : "Move per frame";
      note.innerHTML = sim.useDt ? "Speed is in <b>pixels per second</b>: the ball takes the same time to cross, whatever the frame rate." : "Speed is in <b>pixels per frame</b>: a slow computer means a slow game. Turn on Slow draw to see it.";
    });
    btn(".block", function () {
      sim.blockReq = true;
      note.innerHTML = "<code>input()</code> in <code>update</code>: the loop is stuck for 2 s. No events, no drawing. Press keys meanwhile: they wait in the queue.";
    });
    btn(".pause", function (b) {
      if (!paused) { pausedAt = now(); paused = true; b.textContent = "Run"; b.classList.add("on"); }
      else { offset = performance.now() - origin - pausedAt; paused = false; b.textContent = "Pause"; b.classList.remove("on"); }
    });
    function printState() {
      sim = new LoopSim();
      frozenNow = null;
      var t = 0;
      sim.queue.push({ t: 140 });
      for (; sim.next <= 430;) sim.frame(sim.next);
      sim.slow = true;
      for (; sim.next <= 700;) sim.frame(sim.next);
      sim.slow = false; sim.blockReq = true;
      sim.frame(sim.next);
      sim.queue.push({ t: 1150 });
      t = 1600;
      sim.advance(t);
      frozenNow = t;
      note.innerHTML = "A key handled within one frame; slow draws (wide teal); then <code>input()</code> blocks the loop and a second key press waits in the queue.";
      render(t);
    }
    window.addEventListener("beforeprint", function () { if (raf) cancelAnimationFrame(raf); raf = null; printState(); });
    window.addEventListener("afterprint", function () { frozenNow = null; sim = new LoopSim(); origin = performance.now(); offset = 0; paused = false; if (!raf) loop(); });
    note.innerHTML = "The loop runs at 30 fps. Press a key, try Slow draw with and without × dt, then call <code>input()</code>.";
    loop();
  });

  /* -----------------------------------------------------------------------
     Button click state machine (Ch7): <div class="demo" data-demo="button"></div>
     Use the mouse on the button (or the scripted gestures). The state diagram
     shows idle / armed / disarmed and the transition taken; the counters compare
     Button (state machine) with the naive "MOUSEBUTTONUP inside the rect" check.
     ----------------------------------------------------------------------- */
  var BTN_R = { x: 130, y: 95, w: 170, h: 62 };
  var BTN_STATES = { idle: { x: 20, y: 95 }, armed: { x: 250, y: 20 }, disarmed: { x: 250, y: 170 } };
  var BTN_TRANS = {
    "idle>armed": { label: "down inside", d: "M118,105 C160,60 200,48 248,42" , lx: 150, ly: 62 },
    "armed>idle": { label: "up inside → on_click()", d: "M262,64 C230,96 190,108 120,116", lx: 196, ly: 104, hot: true },
    "armed>disarmed": { label: "move outside", d: "M330,64 L330,168", lx: 384, ly: 120 },
    "disarmed>armed": { label: "move inside", d: "M300,168 L300,64", lx: 252, ly: 120 },
    "disarmed>idle": { label: "up (anywhere)", d: "M248,196 C190,190 150,170 100,142", lx: 160, ly: 196 }
  };
  var BTN_SCRIPTS = {
    click: { label: "Normal click", steps: [[60, 40, "move"], [210, 125, "move"], [210, 125, "down"], [212, 127, "up"]] },
    outside: { label: "Press outside, release on it", steps: [[60, 40, "move"], [60, 40, "down"], [140, 80, "move"], [210, 125, "move"], [210, 125, "up"]] },
    cancel: { label: "Press, slide off, release", steps: [[210, 125, "move"], [210, 125, "down"], [300, 160, "move"], [380, 210, "move"], [380, 210, "up"]] },
    back: { label: "Slide off and back", steps: [[210, 125, "move"], [210, 125, "down"], [380, 210, "move"], [230, 130, "move"], [230, 130, "up"]] }
  };
  document.querySelectorAll('.demo[data-demo="button"]').forEach(function (d) {
    d.innerHTML =
      '<div class="demo-btn">' +
      '<div class="side"><svg class="win" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 430 250"></svg>' +
      '<div class="ctrls">' + Object.keys(BTN_SCRIPTS).map(function (k) { return '<button type="button" data-s="' + k + '">' + BTN_SCRIPTS[k].label + "</button>"; }).join("") +
      '<button type="button" class="reset">Reset</button></div>' +
      '<div class="counts"></div></div>' +
      '<div class="side"><svg class="sm" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 240"></svg><pre class="run-out out"></pre></div></div>';
    var win = d.querySelector(".win"), smv = d.querySelector(".sm"), out = d.querySelector(".out"), counts = d.querySelector(".counts");
    var st, busy = false;
    function reset() { st = { state: "idle", trans: null, clicks: 0, naive: 0, log: [], cur: null, pressed: false, inside: false }; }
    function inside(p) { return p[0] >= BTN_R.x && p[0] <= BTN_R.x + BTN_R.w && p[1] >= BTN_R.y && p[1] <= BTN_R.y + BTN_R.h; }
    function send(kind, p) {
      var ins = inside(p), before = st.state, name = { down: "MOUSEBUTTONDOWN", move: "MOUSEMOTION", up: "MOUSEBUTTONUP" }[kind];
      st.cur = p;
      if (kind === "down") st.pressed = true;
      if (kind === "up") st.pressed = false;
      var clicked = false;
      if (st.state === "idle") { if (kind === "down" && ins) st.state = "armed"; }
      else if (st.state === "armed") {
        if (kind === "up") { st.state = "idle"; if (ins) { clicked = true; st.clicks++; } }
        else if (!ins) st.state = "disarmed";
      } else if (st.state === "disarmed") {
        if (kind === "up") st.state = "idle";
        else if (ins) st.state = "armed";
      }
      if (kind === "up" && ins) st.naive++;
      var changed = before !== st.state;
      st.trans = changed ? before + ">" + st.state : null;
      if (st.trans === "armed>idle" && !clicked) st.trans = null;      // a release outside without a motion first
      if (kind !== "move" || changed || ins !== st.inside) {
        st.log.push(name.padEnd(16) + (ins ? "inside " : "outside") + "  " + (changed ? before + " → " + st.state : "(" + st.state + ")") + (clicked ? "   on_click()!" : ""));
      }
      st.inside = ins;
      draw();
    }
    function draw() {
      var R = BTN_R, armed = st.state === "armed";
      var h = '<rect x="1" y="1" width="428" height="248" rx="10" fill="#F5F7FA" stroke="#D0D7E2"/>' +
        '<text x="14" y="24" font-size="13" fill="#5F6368">use your mouse on the button</text>' +
        '<rect x="' + R.x + '" y="' + R.y + '" width="' + R.w + '" height="' + R.h + '" rx="12" fill="' + (armed ? "#E0006C" : "#1A2B4C") + '"/>' +
        '<text x="' + (R.x + R.w / 2) + '" y="' + (R.y + 39) + '" text-anchor="middle" font-size="22" font-weight="700" fill="#FFFFFF">+1</text>';
      if (st.cur) h += '<path transform="translate(' + st.cur[0] + "," + st.cur[1] + ')" d="M0,0 L0,20 L5,15 L9,24 L12,23 L8,14 L15,14 z" fill="' + (st.pressed ? "#E0006C" : "#FFFFFF") + '" stroke="#202124" stroke-width="1.3" pointer-events="none"/>';
      win.innerHTML = h;
      var g = '<defs><marker id="bt-a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#1A2B4C"/></marker>' +
        '<marker id="bt-h" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#E0006C"/></marker></defs>';
      g += '<circle cx="10" cy="40" r="7" fill="#1A2B4C"/><path d="M14,46 L40,92" stroke="#1A2B4C" stroke-width="1.5" marker-end="url(#bt-a)"/>';
      Object.keys(BTN_TRANS).forEach(function (k) {
        var tr = BTN_TRANS[k]; if (!tr.d) return;
        var hot = st.trans === k;
        g += '<path d="' + tr.d + '" fill="none" stroke="' + (hot ? "#E0006C" : "#1A2B4C") + '" stroke-width="' + (hot ? 3.2 : 1.5) + '" marker-end="url(#' + (hot ? "bt-h" : "bt-a") + ')"/>';
        g += '<text x="' + tr.lx + '" y="' + tr.ly + '" text-anchor="middle" font-size="12.5" font-weight="' + (hot ? 700 : 400) + '" fill="' + (hot ? "#E0006C" : "#5F6368") + '">' + esc(tr.label) + "</text>";
      });
      Object.keys(BTN_STATES).forEach(function (k) {
        var s = BTN_STATES[k], on = st.state === k;
        g += '<rect x="' + s.x + '" y="' + s.y + '" width="100" height="44" rx="20" fill="' + (on ? "#FCE4EC" : "#EEF4FE") + '" stroke="' + (on ? "#E0006C" : "#1A2B4C") + '" stroke-width="' + (on ? 3 : 1.5) + '"/>' +
          '<text x="' + (s.x + 50) + '" y="' + (s.y + 28) + '" text-anchor="middle" font-size="16" font-weight="700" fill="#1A2B4C">' + k + "</text>";
      });
      smv.innerHTML = g;
      out.textContent = st.log.slice(-7).join("\n");
      counts.innerHTML = '<span class="pill">Button: <b>' + st.clicks + "</b> click" + (st.clicks === 1 ? "" : "s") + '</span> <span class="pill red">naive "up inside" check: <b>' + st.naive + "</b></span>";
    }
    function pt(e) {
      var r = win.getBoundingClientRect();
      return [Math.round((e.clientX - r.left) * 430 / r.width), Math.round((e.clientY - r.top) * 250 / r.height)];
    }
    win.addEventListener("pointerdown", function (e) { if (busy) return; e.preventDefault(); win.setPointerCapture(e.pointerId); send("down", pt(e)); });
    win.addEventListener("pointermove", function (e) { if (busy) return; send("move", pt(e)); });
    win.addEventListener("pointerup", function (e) { if (busy) return; send("up", pt(e)); });
    function play(k, instant) {
      var steps = BTN_SCRIPTS[k].steps, i = 0;
      st.log.push("# " + BTN_SCRIPTS[k].label);
      if (instant) { steps.forEach(function (s) { send(s[2], [s[0], s[1]]); }); return; }
      busy = true;
      (function next() {
        if (i >= steps.length) { busy = false; return; }
        var s = steps[i++];
        send(s[2], [s[0], s[1]]);
        setTimeout(next, 650);
      })();
    }
    d.querySelectorAll("button[data-s]").forEach(function (b) {
      b.addEventListener("click", function (e) { e.stopPropagation(); if (!busy) play(b.getAttribute("data-s"), false); });
    });
    d.querySelector(".reset").addEventListener("click", function (e) { e.stopPropagation(); if (!busy) { reset(); draw(); } });
    window.addEventListener("beforeprint", function () {
      reset(); play("click", true); play("outside", true); play("cancel", true);
      st.cur = [380, 210]; draw();
    });
    reset(); draw();
  });

  /* -----------------------------------------------------------------------
     Request/response inspector (Ch8):
       <div class="demo" data-demo="http"><script type="application/json">{"recorded": "…", "exchanges": […]}</script></div>
     Each exchange (recorded for real by tools/record_http.py) has method, url, host, path,
     query [[k, v]], reqHeaders, status, reason, ms, resHeaders, body, note. Pick one: the
     request appears at once, the response after the time it really took (capped).
     data-start="key" picks the exchange shown first and in print.
     ----------------------------------------------------------------------- */
  document.querySelectorAll('.demo[data-demo="http"]').forEach(function (d) {
    var data = JSON.parse(d.querySelector("script").textContent), ex = data.exchanges;
    var start = d.getAttribute("data-start") || ex[0].key, timer = null;
    d.innerHTML =
      '<div class="demo-http">' +
      '<div class="ctrls">' + ex.map(function (e) { return '<button type="button" data-k="' + esc(e.key) + '">' + esc(e.label) + "</button>"; }).join("") + "</div>" +
      '<div class="panes"><div class="pane req"><div class="ph">REQUEST <span class="hint">what Python sends</span></div><pre class="wire"></pre><table class="url"></table></div>' +
      '<div class="pane res"><div class="ph">RESPONSE <span class="ms"></span></div><pre class="wire"></pre><pre class="body"></pre></div></div>' +
      '<div class="note"></div><div class="hint">Recorded from the real APIs on ' + esc(data.recorded) + ". Bodies are trimmed to fit.</div></div>";
    var req = d.querySelector(".req .wire"), url = d.querySelector(".req .url"), res = d.querySelector(".res .wire"),
      body = d.querySelector(".res .body"), ms = d.querySelector(".res .ms"), note = d.querySelector(".note"), resPane = d.querySelector(".pane.res");
    function cls(st) { return st < 300 ? "ok" : st < 400 ? "redir" : st < 500 ? "client" : "server"; }
    function show(k, instant) {
      var e = ex.filter(function (x) { return x.key === k; })[0];
      d.querySelectorAll("button[data-k]").forEach(function (b) { b.classList.toggle("on", b.getAttribute("data-k") === k); });
      var q = e.query.length ? '<span class="q">?' + e.query.map(function (p) { return esc(p[0]) + "=" + esc(encodeURIComponent(p[1])); }).join("&amp;") + "</span>" : "";
      req.innerHTML = '<span class="m">' + esc(e.method) + '</span> <span class="p">' + esc(e.path) + "</span>" + q + " HTTP/1.1\n" +
        e.reqHeaders.map(function (h) { return '<span class="h">' + esc(h[0]) + ":</span> " + esc(h[1]); }).join("\n");
      url.innerHTML = '<tr><th>scheme</th><td>https</td><td class="c">encrypted HTTP</td></tr>' +
        "<tr><th>host</th><td>" + esc(e.host) + '</td><td class="c">which server</td></tr>' +
        '<tr><th>path</th><td class="p">' + esc(e.path) + '</td><td class="c">which resource</td></tr>' +
        e.query.map(function (p, i) { return '<tr><th>' + (i ? "" : "query") + '</th><td class="q">' + esc(p[0]) + " = " + esc(p[1]) + "</td><td class=\"c\">" + (i ? "" : "options") + "</td></tr>"; }).join("");
      note.innerHTML = e.note;
      clearTimeout(timer);
      function respond() {
        resPane.classList.remove("waiting");
        res.innerHTML = 'HTTP/1.1 <span class="st ' + cls(e.status) + '">' + e.status + " " + esc(e.reason) + "</span>\n" +
          e.resHeaders.map(function (h) { return '<span class="h">' + esc(h[0]) + ":</span> " + esc(h[1]); }).join("\n");
        body.textContent = e.body;
        ms.textContent = "after " + e.ms + " ms";
      }
      if (instant) { respond(); return; }
      resPane.classList.add("waiting");
      res.textContent = "waiting for the server…"; body.textContent = ""; ms.textContent = "";
      timer = setTimeout(respond, Math.min(e.ms, 900));
    }
    d.querySelectorAll("button[data-k]").forEach(function (b) {
      b.addEventListener("click", function (ev) { ev.stopPropagation(); show(b.getAttribute("data-k"), false); });
    });
    window.addEventListener("beforeprint", function () { show(start, true); });
    show(start, true);
  });

  /* -----------------------------------------------------------------------
     Race stepper (Ch9): <div class="demo" data-demo="race"></div>
     Two threads each run account.deposit(100) on one account (balance 1000).
     You choose which thread runs its next step. "Lock" adds acquire/release:
     a thread that tries to acquire a lock someone else holds has to wait.
     ----------------------------------------------------------------------- */
  var RACE_PLAIN = [
    { op: "read", code: "new = self.balance", bc: "LOAD_ATTR" },
    { op: "add", code: "new = new + amount", bc: "BINARY_OP +" },
    { op: "write", code: "self.balance = new", bc: "STORE_ATTR" }
  ];
  var RACE_LOCKED = [{ op: "acquire", code: "with self._lock:", bc: "acquire" }]
    .concat(RACE_PLAIN.map(function (s) { return { op: s.op, code: "    " + s.code, bc: s.bc }; }))
    .concat([{ op: "release", code: "(end of with)", bc: "release" }]);
  var RACE_BAD = [1, 2, 1, 1, 2, 2];
  document.querySelectorAll('.demo[data-demo="race"]').forEach(function (d) {
    d.innerHTML =
      '<div class="demo-race">' +
      '<div class="rt" data-t="1"></div><div class="mem"></div><div class="rt" data-t="2"></div></div>' +
      '<div class="ctrls"><button type="button" class="s1">Step thread 1</button><button type="button" class="s2">Step thread 2</button>' +
      '<button type="button" class="play">Play: T1 read, T2 read, …</button><button type="button" class="lock">Lock: off</button><button type="button" class="reset">Reset</button></div>' +
      '<div class="race-foot"><div class="note"></div><pre class="run-out out"></pre></div>';
    var mem = d.querySelector(".mem"), note = d.querySelector(".note"), out = d.querySelector(".out");
    var st, locked = false, busy = false;
    function prog() { return locked ? RACE_LOCKED : RACE_PLAIN; }
    function reset() { st = { balance: 1000, holder: null, th: { 1: { pc: 0, reg: null, waiting: false }, 2: { pc: 0, reg: null, waiting: false } }, log: [], last: null }; }
    function finished(t) { return st.th[t].pc >= prog().length; }
    function step(t) {
      var me = st.th[t], other = t === 1 ? 2 : 1, p = prog();
      if (me.pc >= p.length) { note.innerHTML = "Thread " + t + " has finished its deposit."; return; }
      var s = p[me.pc], msg = "";
      st.last = t;
      if (s.op === "acquire") {
        if (st.holder && st.holder !== t) {
          me.waiting = true;
          st.log.push("T" + t + "  acquire → WAIT (T" + st.holder + " holds the lock)");
          note.innerHTML = "Thread " + t + " <b>waits</b>: thread " + st.holder + " holds the lock. Nothing it does can interleave with thread " + st.holder + "'s read-add-write.";
          draw(); return;
        }
        st.holder = t; me.waiting = false; msg = "acquire → got the lock";
      } else if (s.op === "read") { me.reg = st.balance; msg = "read balance → new = " + me.reg; }
      else if (s.op === "add") { me.reg += 100; msg = "add 100 → new = " + me.reg; }
      else if (s.op === "write") {
        var overwrote = st.balance !== me.reg - 100;
        st.balance = me.reg; msg = "write balance = " + me.reg + (overwrote ? "   ← overwrites T" + other + "'s deposit!" : "");
      } else if (s.op === "release") { st.holder = null; msg = "release"; }
      me.pc++;
      st.log.push("T" + t + "  " + msg);
      if (finished(1) && finished(2)) {
        note.innerHTML = st.balance === 1200 ? "Both deposits counted: <b>1200</b>. " + (locked ? "The lock made read-add-write one step." : "This time the order was lucky.")
          : "Two deposits of 100, but the balance is <b>" + st.balance + "</b>: one update was <b>lost</b>. Both threads read 1000 before either wrote.";
      } else if (s.op === "read" && st.th[other].reg !== null && st.th[other].pc > 0 && !finished(other) && !locked) {
        note.innerHTML = "Both threads now hold a copy of the <b>same old balance</b>. Whoever writes last wins.";
      } else note.innerHTML = "Thread " + t + ": <code>" + esc(s.code.trim()) + "</code>";
      draw();
    }
    function draw() {
      [1, 2].forEach(function (t) {
        var me = st.th[t], p = prog(), box = d.querySelector('.rt[data-t="' + t + '"]');
        var status = me.waiting ? '<span class="pill yellow">waiting for the lock</span>' : me.pc >= p.length ? '<span class="pill green">finished</span>' : st.last === t ? '<span class="pill pink">just ran</span>' : '<span class="pill">ready</span>';
        box.innerHTML = '<div class="rt-head"><b>Thread ' + t + "</b> · deposit(100) " + status + "</div>" +
          '<div class="rt-code">' + p.map(function (s, i) {
            return '<div class="rl' + (i === me.pc ? " next" : "") + (i < me.pc ? " done" : "") + '"><code>' + esc(s.code) + "</code><small>" + esc(s.bc) + "</small></div>";
          }).join("") + "</div>" +
          '<div class="reg">local <code>new</code> = <b>' + (me.reg === null ? "?" : me.reg) + "</b></div>";
        box.classList.toggle("wait", me.waiting);
      });
      var lockTxt = !locked ? "no lock" : st.holder ? "🔒 held by thread " + st.holder : "🔓 free";
      var done = finished(1) && finished(2);
      mem.innerHTML = '<div class="mem-l">shared memory</div><div class="mem-k"><code>account.balance</code></div>' +
        '<div class="mem-v' + (done ? (st.balance === 1200 ? " good" : " bad") : "") + '">' + st.balance + "</div>" +
        '<div class="mem-e">expected after both: 1200</div><div class="mem-lock' + (locked ? " on" : "") + '">' + lockTxt + "</div>";
      out.textContent = st.log.slice(-8).join("\n");
      d.querySelector(".lock").textContent = "Lock: " + (locked ? "on" : "off");
      d.querySelector(".lock").classList.toggle("on", locked);
    }
    function schedule() {
      if (!locked) return RACE_BAD.slice();
      var s = [], t = 1;
      for (var i = 0; i < 24; i++) { s.push(t); t = t === 1 ? 2 : 1; }
      return s;
    }
    function play(instant) {
      reset(); draw();
      var s = schedule(), i = 0;
      if (instant) { s.forEach(function (t) { if (!(finished(1) && finished(2))) step(t); }); return; }
      busy = true;
      (function next() {
        if (i >= s.length || (finished(1) && finished(2))) { busy = false; return; }
        step(s[i++]);
        setTimeout(next, 750);
      })();
    }
    function btn(cls, fn) { d.querySelector(cls).addEventListener("click", function (e) { e.stopPropagation(); if (!busy) fn(); }); }
    btn(".s1", function () { step(1); });
    btn(".s2", function () { step(2); });
    btn(".play", function () { play(false); });
    btn(".lock", function () { locked = !locked; reset(); draw(); note.innerHTML = locked ? "Each deposit now runs <code>with self._lock:</code>. Try the same order again." : "No lock: any order of steps is possible."; });
    btn(".reset", function () { reset(); draw(); note.innerHTML = "Pick which thread runs next. The scheduler could choose any order."; });
    window.addEventListener("beforeprint", function () { locked = false; play(true); });
    reset(); draw();
    note.innerHTML = "Pick which thread runs next. The scheduler could choose any order.";
  });

  /* -----------------------------------------------------------------------
     Case-study timeline (Ch9): <div class="demo" data-demo="gantt"><script type="application/json">…</script></div>
     The JSON comes from code/ch09/case_study.py (real runs): for each job and mode,
     the total time and one bar [worker, start, end] per job. Buttons switch job;
     Replay redraws the bars at real speed.
     ----------------------------------------------------------------------- */
  var G_JOBS = [["io_job", "I/O job", "16 jobs × wait 0.2 s"], ["cpu_job", "CPU job", "8 jobs × count primes"]];
  var G_MODES = [["sequential", "Sequential", "#5F6368"], ["threads", "Thread pool", "#1A2B4C"], ["processes", "Process pool", "#E0006C"]];
  var G_NOTES = {
    io_job: "While a job waits, nothing stops the others waiting too: 8 threads do 16 waits in about 2 rounds of 0.2 s. The process pool does the same, after about 0.1 s spent starting 8 Python processes.",
    cpu_job: "Threads take turns holding the <b>GIL</b>: their bars are long and overlap, but only one runs Python at a time, so the total barely moves. Processes each have their own interpreter and run on 8 cores at once."
  };
  document.querySelectorAll('.demo[data-demo="gantt"]').forEach(function (d) {
    var data = JSON.parse(d.querySelector("script").textContent);
    d.innerHTML = '<div class="demo-gantt"><div class="side"><svg class="gantt" xmlns="http://www.w3.org/2000/svg"></svg>' +
      '<div class="ctrls">' + G_JOBS.map(function (j) { return '<button type="button" data-j="' + j[0] + '">' + j[1] + "</button>"; }).join("") +
      '<button type="button" class="replay">▶ Replay at real speed</button></div></div>' +
      '<div class="side"><table class="dt full gtab"><tr><th></th>' + G_JOBS.map(function (j) { return "<th>" + j[1] + "</th>"; }).join("") + "</tr>" +
      G_MODES.map(function (m) {
        var best = function (j) { return Math.min.apply(null, G_MODES.map(function (mm) { return data[j[0] + "/" + mm[0]].total; })); };
        return '<tr><td><span class="key" style="background:' + m[2] + '"></span>' + m[1] + "</td>" + G_JOBS.map(function (j) {
          var t = data[j[0] + "/" + m[0]].total;
          return '<td class="' + (t === best(j) ? "best" : "") + '">' + t.toFixed(2) + " s</td>";
        }).join("") + "</tr>";
      }).join("") + '</table><div class="note"></div></div></div>';
    var svg = d.querySelector(".gantt"), note = d.querySelector(".note");
    var job = "io_job", raf = null;
    function lanes(m) { var n = 0; data[job + "/" + m].bars.forEach(function (b) { n = Math.max(n, b[0] + 1); }); return n; }
    function draw(now) {
      var tmax = 0;
      G_MODES.forEach(function (m) { tmax = Math.max(tmax, data[job + "/" + m[0]].total); });
      tmax = Math.ceil(tmax * 2) / 2;
      var X0 = 128, X1 = 790, sx = (X1 - X0) / tmax, LH = 14, y = 40, g = "", sections = [];
      G_MODES.forEach(function (m) { var n = lanes(m[0]); sections.push({ m: m, y: y, n: n }); y += n * LH + 22; });
      var H = y + 6;
      svg.setAttribute("viewBox", "0 0 860 " + H);
      g += '<rect x="0" y="0" width="860" height="' + H + '" rx="10" fill="#FFFFFF" stroke="#D0D7E2"/>';
      for (var t = 0; t <= tmax + 1e-9; t += 0.5) {
        var tx = X0 + t * sx;
        g += '<line x1="' + tx + '" y1="28" x2="' + tx + '" y2="' + (H - 8) + '" stroke="#EEF0F3"/>' +
          '<text x="' + tx + '" y="22" text-anchor="middle" font-size="12" fill="#5F6368">' + t.toFixed(1) + " s</text>";
      }
      sections.forEach(function (sec) {
        var run = data[job + "/" + sec.m[0]];
        g += '<text x="10" y="' + (sec.y + 12) + '" font-size="14" font-weight="700" fill="' + sec.m[2] + '">' + sec.m[1] + "</text>";
        if (sec.n > 1) g += '<text x="10" y="' + (sec.y + 28) + '" font-size="11.5" fill="#5F6368">' + sec.n + " workers</text>";
        g += '<rect x="' + X0 + '" y="' + (sec.y - 2) + '" width="' + (X1 - X0) + '" height="' + (sec.n * LH + 4) + '" fill="#F5F7FA" rx="3"/>';
        run.bars.forEach(function (b) {
          if (b[1] >= now) return;
          var e = Math.min(b[2], now);
          g += '<rect x="' + (X0 + b[1] * sx).toFixed(1) + '" y="' + (sec.y + b[0] * LH + 1) + '" width="' + Math.max(1.5, (e - b[1]) * sx - 1).toFixed(1) +
            '" height="' + (LH - 3) + '" rx="2" fill="' + sec.m[2] + '" opacity=".85"/>';
        });
        if (now >= run.total) {
          var ex = X0 + run.total * sx;
          g += '<line x1="' + ex + '" y1="' + (sec.y - 4) + '" x2="' + ex + '" y2="' + (sec.y + sec.n * LH + 2) + '" stroke="#202124" stroke-width="1.6" stroke-dasharray="3 2"/>' +
            '<text x="' + (ex + 5) + '" y="' + (sec.y + Math.min(sec.n, 2) * LH / 2 + 9) + '" font-size="13" font-weight="700" fill="#202124">' + run.total.toFixed(2) + " s</text>";
        }
      });
      if (now < tmax) g += '<line x1="' + (X0 + now * sx) + '" y1="28" x2="' + (X0 + now * sx) + '" y2="' + (H - 8) + '" stroke="#E0006C" stroke-width="2"/>';
      svg.innerHTML = g;
    }
    function choose(j) {
      job = j;
      d.querySelectorAll("button[data-j]").forEach(function (b) { b.classList.toggle("on", b.getAttribute("data-j") === j); });
      var info = G_JOBS.filter(function (x) { return x[0] === j; })[0];
      note.innerHTML = "<b>" + info[1] + "</b> (" + info[2] + "). " + G_NOTES[j];
      if (raf) cancelAnimationFrame(raf); raf = null;
      draw(1e9);
    }
    function replay() {
      if (raf) cancelAnimationFrame(raf);
      var t0 = performance.now(), tmax = 0;
      G_MODES.forEach(function (m) { tmax = Math.max(tmax, data[job + "/" + m[0]].total); });
      (function frame() {
        var now = (performance.now() - t0) / 1000;
        draw(now);
        raf = now < tmax + 0.05 ? requestAnimationFrame(frame) : null;
        if (!raf) draw(1e9);
      })();
    }
    d.querySelectorAll("button[data-j]").forEach(function (b) { b.addEventListener("click", function (e) { e.stopPropagation(); choose(b.getAttribute("data-j")); }); });
    d.querySelector(".replay").addEventListener("click", function (e) { e.stopPropagation(); replay(); });
    window.addEventListener("beforeprint", function () { choose("cpu_job"); });
    choose("io_job");
  });
  /* -----------------------------------------------------------------------
     Async task timeline (Ch10): <div class="demo" data-demo="async"></div>
     Three coroutines fetch a Pokémon each: parse (CPU, on the loop) → await the
     network → parse. Modes: await one by one, gather, and gather with time.sleep
     inside (the loop is blocked). The rows show the loop (one thread) and each task:
     running, waiting at an await, or ready in the queue.
     ----------------------------------------------------------------------- */
  var AS_TASKS = [
    { name: "pikachu", col: "#E0006C", io: 200 },
    { name: "eevee", col: "#1A2B4C", io: 150 },
    { name: "snorlax", col: "#009688", io: 250 }
  ];
  var AS_CPU = 20;
  var AS_MODES = {
    seq: { label: "await one by one", code: "async def main():\n    for name in names:\n        data = await fetch(name)\n\nasync def fetch(name):\n    r = await client.get(url(name))\n    return parse(r)",
      note: "Each <code>await</code> waits for its own request, and the <b>next request has not started</b>. Correct, but no faster than plain code. Look at the idle loop." },
    gather: { label: "gather", code: "async def main():\n    await asyncio.gather(\n        *(fetch(n) for n in names))\n\nasync def fetch(name):\n    r = await client.get(url(name))\n    return parse(r)",
      note: "All three start at once. At each <code>await</code> a task <b>hands the loop back</b>; the loop runs whoever is ready. The total time is the slowest request, plus a little parsing." },
    block: { label: "gather + time.sleep", code: "async def main():\n    await asyncio.gather(\n        *(fetch(n) for n in names))\n\nasync def fetch(name):\n    r = requests.get(url(name))  # blocks!\n    return parse(r)",
      note: "<code>requests.get</code> (or <code>time.sleep</code>) never hands the loop back: the <b>whole loop is stuck</b> (yellow). gather can't help: it is as slow as one by one." }
  };
  function asSchedule(mode) {
    var segs = [], t = 0, ready = [], timers = [], loop = [];
    var st = AS_TASKS.map(function (k, i) { return { i: i, op: 0, readyAt: null }; });
    function seg(i, kind, a, b) { if (b > a) segs.push({ i: i, kind: kind, a: a, b: b }); }
    function makeReady(task, at) { task.readyAt = at; ready.push(task); }
    if (mode === "seq") makeReady(st[0], 0); else st.forEach(function (s) { makeReady(s, 0); });
    var guard = 0;
    while ((ready.length || timers.length) && guard++ < 100) {
      if (!ready.length) {
        timers.sort(function (a, b) { return a.at - b.at; });
        var tm = timers.shift();
        t = Math.max(t, tm.at); makeReady(tm.task, tm.at);
        continue;
      }
      var s = ready.shift(), k = AS_TASKS[s.i];
      seg(s.i, "ready", s.readyAt, t);
      // run CPU part
      seg(s.i, "run", t, t + AS_CPU); loop.push({ i: s.i, kind: "run", a: t, b: t + AS_CPU }); t += AS_CPU;
      if (s.op === 0) {
        s.op = 1;
        if (mode === "block") {
          seg(s.i, "block", t, t + k.io); loop.push({ i: s.i, kind: "block", a: t, b: t + k.io }); t += k.io;
          seg(s.i, "run", t, t + AS_CPU); loop.push({ i: s.i, kind: "run", a: t, b: t + AS_CPU }); t += AS_CPU;
          s.op = 2; s.done = t;
          if (mode === "seq" && s.i + 1 < st.length) makeReady(st[s.i + 1], t);
        } else {
          seg(s.i, "wait", t, t + k.io);
          timers.push({ at: t + k.io, task: s });
        }
      } else {
        s.op = 2; s.done = t;
        if (mode === "seq" && s.i + 1 < st.length) makeReady(st[s.i + 1], t);
      }
      // timers that fired while this task ran join the queue in order
      timers.sort(function (a, b) { return a.at - b.at; });
      while (timers.length && timers[0].at <= t) { var f = timers.shift(); makeReady(f.task, f.at); }
    }
    return { segs: segs, loop: loop, total: t };
  }
  document.querySelectorAll('.demo[data-demo="async"]').forEach(function (d) {
    d.innerHTML = '<div class="demo-async"><div class="side">' +
      '<div class="ctrls">' + Object.keys(AS_MODES).map(function (m) { return '<button type="button" data-m="' + m + '">' + AS_MODES[m].label + "</button>"; }).join("") + '<button type="button" class="play">▶ Play</button></div>' +
      '<pre class="code xs as-code"></pre><div class="note"></div></div>' +
      '<div class="side"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 300"></svg><div class="stats"></div></div></div>';
    var svg = d.querySelector("svg"), codeBox = d.querySelector(".as-code"), note = d.querySelector(".note"), stats = d.querySelector(".stats");
    var mode = "gather", sched = null, cur = 0, raf = null, startReal = 0, SCALE = 760;   // sim ms shown on the axis
    var X0 = 120, XW = 465, sx = function (ms) { return X0 + ms * XW / SCALE; };
    function draw() {
      var rows = [{ label: "event loop", sub: "one thread" }].concat(AS_TASKS.map(function (k) { return { label: k.name, sub: "task" }; }));
      var g = '<defs><pattern id="as-hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="6" height="6" fill="#FFFFFF"/><line x1="0" y1="0" x2="0" y2="6" stroke="#9AA7BD" stroke-width="2.2"/></pattern></defs>';
      g += '<rect x="0" y="0" width="600" height="300" rx="10" fill="#FFFFFF" stroke="#D0D7E2"/>';
      rows.forEach(function (r, i) {
        var y = 22 + i * 50;
        g += '<text x="12" y="' + (y + 20) + '" font-size="15" font-weight="700" fill="#1A2B4C">' + r.label + '</text><text x="12" y="' + (y + 36) + '" font-size="11.5" fill="#5F6368">' + r.sub + "</text>";
        g += '<rect x="' + X0 + '" y="' + (y + 6) + '" width="' + XW + '" height="30" fill="#F5F7FA"/>';
        if (i === 0) g += '<line x1="8" y1="' + (y + 46) + '" x2="592" y2="' + (y + 46) + '" stroke="#D0D7E2"/>';
      });
      var clip = function (a, b) { return [a, Math.min(b, cur)]; };
      sched.loop.forEach(function (s) {
        var ab = clip(s.a, s.b); if (ab[1] <= ab[0]) return;
        g += '<rect x="' + sx(ab[0]).toFixed(1) + '" y="28" width="' + (sx(ab[1]) - sx(ab[0])).toFixed(1) + '" height="30" fill="' + (s.kind === "block" ? "#F9A825" : AS_TASKS[s.i].col) + '"/>';
      });
      sched.segs.forEach(function (s) {
        var ab = clip(s.a, s.b); if (ab[1] <= ab[0]) return;
        var y = 22 + (s.i + 1) * 50 + 6, x = sx(ab[0]), w = sx(ab[1]) - x;
        if (s.kind === "run") g += '<rect x="' + x.toFixed(1) + '" y="' + y + '" width="' + w.toFixed(1) + '" height="30" fill="' + AS_TASKS[s.i].col + '"/>';
        else if (s.kind === "wait") g += '<rect x="' + x.toFixed(1) + '" y="' + (y + 4) + '" width="' + w.toFixed(1) + '" height="22" fill="url(#as-hatch)" stroke="' + AS_TASKS[s.i].col + '" stroke-width="1.2"/>' + (w > 70 ? '<text x="' + (x + w / 2).toFixed(1) + '" y="' + (y + 20) + '" text-anchor="middle" font-size="12" font-weight="700" fill="#1A2B4C">await (network)</text>' : "");
        else if (s.kind === "block") g += '<rect x="' + x.toFixed(1) + '" y="' + y + '" width="' + w.toFixed(1) + '" height="30" fill="#F9A825"/>' + (w > 70 ? '<text x="' + (x + w / 2).toFixed(1) + '" y="' + (y + 20) + '" text-anchor="middle" font-size="12" font-weight="700" fill="#1A2B4C">blocking call</text>' : "");
        else if (s.kind === "ready") g += '<rect x="' + x.toFixed(1) + '" y="' + (y + 12) + '" width="' + w.toFixed(1) + '" height="6" fill="#B0B8C6"/>';
      });
      for (var ms = 0; ms <= SCALE; ms += 100) g += '<line x1="' + sx(ms) + '" y1="268" x2="' + sx(ms) + '" y2="273" stroke="#5F6368"/><text x="' + sx(ms) + '" y="286" text-anchor="middle" font-size="11" fill="#5F6368">' + ms + " ms</text>";
      g += '<line x1="' + X0 + '" y1="268" x2="' + (X0 + XW) + '" y2="268" stroke="#5F6368"/>';
      if (cur < sched.total) g += '<line x1="' + sx(cur).toFixed(1) + '" y1="22" x2="' + sx(cur).toFixed(1) + '" y2="268" stroke="#E0006C" stroke-width="2"/>';
      else g += '<line x1="' + sx(sched.total).toFixed(1) + '" y1="22" x2="' + sx(sched.total).toFixed(1) + '" y2="268" stroke="#E0006C" stroke-width="2" stroke-dasharray="4 3"/><text x="' + Math.min(560, sx(sched.total) + 4).toFixed(1) + '" y="16" font-size="12.5" font-weight="700" fill="#E0006C" text-anchor="' + (sx(sched.total) > 520 ? "end" : "start") + '">all done: ' + sched.total + " ms</text>";
      svg.innerHTML = g;
      var busy = sched.loop.filter(function (s) { return s.kind === "run"; }).reduce(function (a, s) { return a + s.b - s.a; }, 0);
      var blocked = sched.loop.filter(function (s) { return s.kind === "block"; }).reduce(function (a, s) { return a + s.b - s.a; }, 0);
      stats.innerHTML = '<span class="key run"></span> running on the loop <span class="key wait"></span> waiting at <code>await</code> <span class="key ready"></span> ready, queued <span class="key block"></span> blocked<br>' +
        "Total <b>" + sched.total + " ms</b> · the loop worked <b>" + busy + " ms</b>" + (blocked ? ", was blocked <b>" + blocked + " ms</b>" : "") + ", and was free the rest of the time.";
    }
    function setMode(m) {
      mode = m; sched = asSchedule(m);
      d.querySelectorAll("button[data-m]").forEach(function (b) { b.classList.toggle("on", b.getAttribute("data-m") === m); });
      codeBox.textContent = AS_MODES[m].code; note.innerHTML = AS_MODES[m].note;
    }
    function play() {
      if (raf) cancelAnimationFrame(raf);
      cur = 0; startReal = performance.now();
      (function tick() {
        cur = Math.min(sched.total, (performance.now() - startReal) / 3.2);
        draw();
        raf = cur < sched.total ? requestAnimationFrame(tick) : null;
      })();
    }
    d.querySelectorAll("button[data-m]").forEach(function (b) { b.addEventListener("click", function (e) { e.stopPropagation(); setMode(b.getAttribute("data-m")); play(); }); });
    d.querySelector(".play").addEventListener("click", function (e) { e.stopPropagation(); play(); });
    window.addEventListener("beforeprint", function () { if (raf) cancelAnimationFrame(raf); raf = null; setMode("gather"); cur = sched.total; draw(); });
    setMode("gather"); cur = sched.total; draw();
  });

  /* -----------------------------------------------------------------------
     Semaphore limit (Ch10): <div class="demo" data-demo="sem"></div>
     24 requests with a Semaphore(limit). A slider sets the limit; the Gantt chart
     shows when each request runs. With "server allows 8 at once" on, a request that
     arrives when 8 are already in flight gets 429 Too Many Requests.
     ----------------------------------------------------------------------- */
  var SEM_N = 24, SEM_LAT = [];
  for (var si = 0; si < SEM_N; si++) SEM_LAT.push(150 + ((si * 5 + 3) % 7) * 25);
  function semSchedule(limit, strict) {
    var slots = [], reqs = [], active = [];
    for (var i = 0; i < limit; i++) slots.push(0);
    for (i = 0; i < SEM_N; i++) {
      slots.sort(function (a, b) { return a - b; });
      var start = slots[0];
      active = active.filter(function (r) { return r.end > start; });
      var reject = strict && active.length >= 8;
      var end = start + (reject ? 40 : SEM_LAT[i]);
      var r = { i: i, start: start, end: end, ok: !reject };
      reqs.push(r); active.push(r); slots[0] = end;
    }
    var total = Math.max.apply(null, reqs.map(function (r) { return r.end; }));
    var peak = 0;
    reqs.forEach(function (r) { var n = reqs.filter(function (q) { return q.start <= r.start && q.end > r.start; }).length; peak = Math.max(peak, n); });
    return { reqs: reqs, total: total, peak: peak, rejected: reqs.filter(function (r) { return !r.ok; }).length };
  }
  document.querySelectorAll('.demo[data-demo="sem"]').forEach(function (d) {
    d.innerHTML = '<div class="demo-sem"><div class="side">' +
      '<pre class="code xs">sem = asyncio.Semaphore(<b class="lim">6</b>)\n\nasync def fetch(name):\n    async with sem:\n        r = await client.get(url(name))\n    return parse(r)\n\nawait asyncio.gather(\n    *(fetch(n) for n in names))   <span class="c"># 24</span></pre>' +
      '<label class="slider">limit <input type="range" min="1" max="24" value="6"><b class="lim">6</b></label>' +
      '<div class="ctrls"><button type="button" class="strict">Server allows 8 at once</button><button type="button" class="play">▶ Play</button></div>' +
      '<div class="stats"></div><div class="note"></div></div>' +
      '<div class="side"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 380"></svg></div></div>';
    var svg = d.querySelector("svg"), range = d.querySelector("input"), stats = d.querySelector(".stats"), note = d.querySelector(".note");
    var limit = 6, strict = false, sched, cur = 0, raf = null, t0 = 0;
    function maxTime() { return Math.max(1300, sched.total); }
    function draw() {
      var W = 560, X0 = 44, XW = 500, span = maxTime(), sx = function (ms) { return X0 + ms * XW / span; }, rowH = 11.2;
      var g = '<rect x="0" y="0" width="560" height="380" rx="10" fill="#FFFFFF" stroke="#D0D7E2"/>';
      g += '<text x="12" y="18" font-size="12" fill="#5F6368">each row is one request (time →)</text>';
      sched.reqs.forEach(function (r) {
        var y = 28 + r.i * rowH;
        if (r.i % 4 === 0) g += '<text x="' + (X0 - 6) + '" y="' + (y + 8.5) + '" text-anchor="end" font-size="10" fill="#5F6368">#' + (r.i + 1) + "</text>";
        if (r.start > 0) { var wb = Math.min(r.start, cur); if (wb > 0) g += '<rect x="' + X0 + '" y="' + (y + 4) + '" width="' + (sx(wb) - X0).toFixed(1) + '" height="2" fill="#B0B8C6"/>'; }
        var b = Math.min(r.end, cur);
        if (b > r.start) g += '<rect x="' + sx(r.start).toFixed(1) + '" y="' + y + '" width="' + Math.max(1, sx(b) - sx(r.start)).toFixed(1) + '" height="' + (rowH - 2.5) + '" rx="2" fill="' + (r.ok ? "#1A2B4C" : "#C62828") + '"/>';
        if (!r.ok && cur >= r.end) g += '<text x="' + (sx(r.end) + 4).toFixed(1) + '" y="' + (y + 8.5) + '" font-size="10" font-weight="700" fill="#C62828">429</text>';
      });
      // in-flight count over time
      var base = 28 + SEM_N * rowH + 58, hmax = 46, pts = [];
      for (var ms = 0; ms <= Math.min(cur, span); ms += 5) {
        var n = sched.reqs.filter(function (r) { return r.start <= ms && r.end > ms; }).length;
        pts.push(sx(ms).toFixed(1) + "," + (base - n * hmax / 24).toFixed(1));
      }
      g += '<text x="12" y="' + (base - hmax - 4) + '" font-size="12" fill="#5F6368">requests in flight</text>';
      if (strict) g += '<line x1="' + X0 + '" y1="' + (base - 8 * hmax / 24).toFixed(1) + '" x2="' + (X0 + XW) + '" y2="' + (base - 8 * hmax / 24).toFixed(1) + '" stroke="#C62828" stroke-dasharray="4 3"/><text x="' + (X0 + XW) + '" y="' + (base - 8 * hmax / 24 - 4).toFixed(1) + '" text-anchor="end" font-size="10.5" fill="#C62828">server limit 8</text>';
      if (pts.length > 1) g += '<polyline points="' + pts.join(" ") + '" fill="none" stroke="#E0006C" stroke-width="2"/>';
      g += '<line x1="' + X0 + '" y1="' + base + '" x2="' + (X0 + XW) + '" y2="' + base + '" stroke="#5F6368"/>';
      for (ms = 0; ms <= span; ms += 200) g += '<text x="' + sx(ms) + '" y="' + (base + 14) + '" text-anchor="middle" font-size="10.5" fill="#5F6368">' + ms + "</text>";
      g += '<text x="' + (X0 + XW) + '" y="' + (base + 26) + '" text-anchor="end" font-size="10.5" fill="#5F6368">ms</text>';
      svg.innerHTML = g;
      var done = cur >= sched.total;
      stats.innerHTML = "Peak in flight <b>" + sched.peak + "</b> · total <b>" + (done ? sched.total + " ms" : "…") + "</b>" + (strict ? " · refused (429) <b>" + sched.rejected + "</b>" : "");
    }
    function update() {
      sched = semSchedule(limit, strict);
      d.querySelectorAll(".lim").forEach(function (e) { e.textContent = limit; });
      var msg;
      if (limit === 1) msg = "Limit 1: one request at a time, as slow as plain code.";
      else if (strict && sched.rejected) msg = "Too greedy: the server refuses " + sched.rejected + " requests with <b>429 Too Many Requests</b>. They finish fast because they <b>failed</b>, and now need a retry with backoff (Ch8).";
      else if (limit >= 24) msg = "No limit: all 24 at once. Fastest here, but a real server may refuse you, or ban your key.";
      else msg = "At most <b>" + limit + "</b> in flight: when one finishes, the next waiting task gets its slot.";
      note.innerHTML = msg;
    }
    function play() {
      if (raf) cancelAnimationFrame(raf);
      t0 = performance.now();
      (function tick() {
        cur = (performance.now() - t0) / 1.6;
        if (cur >= sched.total) cur = sched.total;
        draw();
        raf = cur < sched.total ? requestAnimationFrame(tick) : null;
      })();
    }
    range.addEventListener("input", function () { limit = +range.value; update(); cur = sched.total; draw(); });
    range.addEventListener("change", function () { play(); });
    range.addEventListener("keydown", function (e) { e.stopPropagation(); });
    d.querySelector(".strict").addEventListener("click", function (e) { e.stopPropagation(); strict = !strict; this.classList.toggle("on", strict); update(); play(); });
    d.querySelector(".play").addEventListener("click", function (e) { e.stopPropagation(); play(); });
    window.addEventListener("beforeprint", function () { if (raf) cancelAnimationFrame(raf); raf = null; cur = sched.total; draw(); });
    update(); cur = sched.total; draw();
  });

  /* -----------------------------------------------------------------------
     Frozen game (Ch10): <div class="demo" data-demo="frozen"></div>
     A bouncing ball at 60 fps. "Load high scores" either blocks the loop for 1.5 s
     (nothing moves, the window says Not Responding, key presses pile up) or hands the
     call to a background thread (the ball keeps moving; the scores appear later).
     A bar chart shows how long each recent frame took.
     ----------------------------------------------------------------------- */
  document.querySelectorAll('.demo[data-demo="frozen"]').forEach(function (d) {
    d.innerHTML = '<div class="demo-frozen"><div class="side"><svg class="screen" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 520 250"></svg>' +
      '<svg class="bars" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 520 110"></svg></div>' +
      '<div class="side"><div class="ctrls"><button type="button" class="blk">Load high scores: blocking</button><button type="button" class="bg">Load high scores: background thread</button><button type="button" class="jump">Jump ⎵</button></div>' +
      '<pre class="code xs fz-code"></pre><div class="stats"></div><div class="note"></div></div></div>';
    var screen = d.querySelector(".screen"), bars = d.querySelector(".bars"), codeBox = d.querySelector(".fz-code"), stats = d.querySelector(".stats"), note = d.querySelector(".note");
    var CODE_BLK = "if load_pressed:\n    scores = get_high_scores()   # 1.5 s\n# update, draw, flip ...", CODE_BG = "if load_pressed:                 # Ch9's game_fetch.py\n    threading.Thread(target=lambda: inbox.put(\n        get_high_scores()), daemon=True).start()\ntry:\n    scores = inbox.get_nowait()   # never waits\nexcept queue.Empty:\n    pass";
    var ball, frames, scores, loading, blockedUntil, pendingJumps, lastT, raf = null, jumpV, jumpY, spin;
    function reset() { ball = { x: 60, y: 150, vx: 210, vy: 150 }; frames = []; scores = null; loading = null; blockedUntil = 0; pendingJumps = 0; lastT = performance.now(); jumpV = 0; jumpY = 0; spin = 0; }
    function step(dt, t) {
      ball.x += ball.vx * dt; ball.y += ball.vy * dt;
      if (ball.x < 18 || ball.x > 502) { ball.vx = -ball.vx; ball.x = Math.max(18, Math.min(502, ball.x)); }
      if (ball.y < 50 || ball.y > 232) { ball.vy = -ball.vy; ball.y = Math.max(50, Math.min(232, ball.y)); }
      if (pendingJumps) { jumpV = -260; pendingJumps = 0; }
      if (jumpY < 0 || jumpV < 0) { jumpV += 900 * dt; jumpY = Math.min(0, jumpY + jumpV * dt); if (jumpY === 0) jumpV = 0; }
      spin += dt * 6;
      if (loading && t >= loading) { scores = [["ploy", 990], ["nok", 870], ["ton", 640]]; loading = null; note.innerHTML = "The scores arrived, and the game <b>never stopped</b>: the longest frame stayed near 17 ms."; }
    }
    function drawScreen(t, frozen) {
      var g = '<rect x="0" y="0" width="520" height="250" rx="10" fill="#F5F7FA" stroke="#D0D7E2"/>';
      g += '<rect x="0" y="0" width="520" height="34" rx="10" fill="#1A2B4C"/><rect x="0" y="20" width="520" height="14" fill="#1A2B4C"/><text x="14" y="23" font-size="14" font-weight="700" fill="#FFFFFF">My Game' + (frozen ? " (Not Responding)" : "") + "</text>";
      g += '<rect x="20" y="' + (230 + jumpY - 22).toFixed(1) + '" width="22" height="22" rx="4" fill="#009688"/>';
      g += '<circle cx="' + ball.x.toFixed(1) + '" cy="' + ball.y.toFixed(1) + '" r="16" fill="#E0006C"/>';
      if (loading) {
        g += '<g transform="translate(470,62) rotate(' + (spin * 57.3).toFixed(0) + ')"><path d="M0,-12 A12,12 0 1,1 -12,0" fill="none" stroke="#1A2B4C" stroke-width="3.5" stroke-linecap="round"/></g>';
        g += '<text x="448" y="66" text-anchor="end" font-size="14" fill="#1A2B4C">loading high scores…</text>';
      }
      if (scores) scores.forEach(function (s, i) { g += '<text x="380" y="' + (64 + i * 20) + '" font-size="15" font-family="monospace" font-weight="700" fill="#1A2B4C">' + s[0] + "  " + s[1] + "</text>"; });
      if (frozen) g += '<rect x="0" y="34" width="520" height="216" fill="#FFFFFF" opacity=".55"/><text x="260" y="150" text-anchor="middle" font-size="19" font-weight="700" fill="#B26A00">frozen: waiting for the server…</text>' + (pendingJumps ? '<text x="260" y="176" text-anchor="middle" font-size="14" fill="#E0006C">' + pendingJumps + " key press" + (pendingJumps > 1 ? "es" : "") + " waiting in the queue</text>" : "");
      screen.innerHTML = g;
    }
    function drawBars(t) {
      var g = '<rect x="0" y="0" width="520" height="110" rx="10" fill="#FFFFFF" stroke="#D0D7E2"/>', base = 92, sy = 1.6;
      g += '<text x="10" y="16" font-size="12" fill="#5F6368">how long each frame took (last 2 s)</text>';
      var recent = frames.filter(function (f) { return f.t > t - 2000; }), x = 516;
      for (var i = recent.length - 1; i >= 0 && x > 6; i--) {
        var f = recent[i], w = Math.max(2, f.dur / 2000 * 510), h = Math.min(66, f.dur * sy);
        x -= w;
        g += '<rect x="' + Math.max(4, x).toFixed(1) + '" y="' + (base - h).toFixed(1) + '" width="' + Math.max(1, w - 0.6).toFixed(1) + '" height="' + h.toFixed(1) + '" fill="' + (f.dur > 100 ? "#F9A825" : "#009688") + '"/>';
        if (f.dur > 100) g += '<text x="' + Math.max(60, x + w / 2).toFixed(1) + '" y="' + (base - h + 16).toFixed(1) + '" text-anchor="middle" font-size="13" font-weight="700" fill="#1A2B4C">one frame: ' + Math.round(f.dur) + " ms</text>";
      }
      g += '<line x1="4" y1="' + (base - 16.7 * sy).toFixed(1) + '" x2="516" y2="' + (base - 16.7 * sy).toFixed(1) + '" stroke="#E0006C" stroke-dasharray="4 3"/><text x="512" y="' + (base - 16.7 * sy - 4).toFixed(1) + '" text-anchor="end" font-size="10.5" fill="#E0006C">16.7 ms = 60 fps</text>';
      g += '<line x1="4" y1="' + base + '" x2="516" y2="' + base + '" stroke="#5F6368"/>';
      bars.innerHTML = g;
      var last = frames.filter(function (f) { return f.t > t - 1000; });
      var worst = recent.reduce(function (a, f) { return Math.max(a, f.dur); }, 0);
      stats.innerHTML = "<b>" + last.length + "</b> frames in the last second · longest frame in the last 2 s <b>" + Math.round(worst) + " ms</b>";
    }
    function loop() {
      var t = performance.now();
      if (t < blockedUntil) { drawScreen(t, t - (blockedUntil - 1500) > 250); drawBars(t); raf = requestAnimationFrame(loop); return; }
      var dt = Math.min(0.1, (t - lastT) / 1000), dur = t - lastT;
      if (blockedUntil && t >= blockedUntil) { scores = [["ploy", 990], ["nok", 870], ["ton", 640]]; blockedUntil = 0; dt = 1 / 60; note.innerHTML = "The scores arrived, but for 1.5 s the game was <b>dead</b>: no frames, no input. The jump you pressed happens only now."; }
      lastT = t;
      frames.push({ t: t, dur: dur });
      frames = frames.filter(function (f) { return f.t > t - 2500; });
      step(dt, t);
      drawScreen(t, false); drawBars(t);
      raf = requestAnimationFrame(loop);
    }
    d.querySelector(".blk").addEventListener("click", function (e) {
      e.stopPropagation(); if (blockedUntil || loading) return;
      scores = null; blockedUntil = performance.now() + 1500; codeBox.textContent = CODE_BLK;
      note.innerHTML = "The call waits for the server <b>inside</b> the loop. Press Jump now: nothing happens until it returns.";
    });
    d.querySelector(".bg").addEventListener("click", function (e) {
      e.stopPropagation(); if (blockedUntil || loading) return;
      scores = null; loading = performance.now() + 1500; codeBox.textContent = CODE_BG;
      note.innerHTML = "A worker thread waits for the server. The loop only <b>polls</b> once a frame (microseconds). Press Jump: it still works.";
    });
    d.querySelector(".jump").addEventListener("click", function (e) { e.stopPropagation(); pendingJumps++; });
    function printState() {
      reset(); var t = 0;
      for (var i = 0; i < 40; i++) { t += 16.7; frames.push({ t: t, dur: 16.7 }); step(1 / 60, t); }
      t += 1500; frames.push({ t: t, dur: 1500 });
      for (i = 0; i < 25; i++) { t += 16.7; frames.push({ t: t, dur: 16.7 }); step(1 / 60, t); }
      loading = t + 9999; step(0, t);
      drawScreen(t, false); drawBars(t);
      codeBox.textContent = CODE_BG;
      note.innerHTML = "The yellow bar: a blocking load froze the game for 1.5 s. Now a background load runs and the ball keeps moving.";
    }
    window.addEventListener("beforeprint", function () { if (raf) cancelAnimationFrame(raf); raf = null; printState(); });
    window.addEventListener("afterprint", function () { reset(); if (!raf) loop(); });
    reset(); codeBox.textContent = CODE_BG; note.innerHTML = "The game runs at 60 fps. Load the high scores both ways, and press Jump while they load.";
    loop();
  });

  /* -----------------------------------------------------------------------
     Scrolling camera (Ch7): <div class="demo" data-demo="camera"></div>
     A side-scroller with one level. Hold ◀ ▶ (or Auto-run) and compare the two
     designs: shift_world (the 2025 platformer moves every sprite's rect) and a
     Camera (sprites keep world coordinates; drawing subtracts camera.x). The
     window looks the same; the table shows what each design stores.
     ----------------------------------------------------------------------- */
  var CAM_PLAT = [
    { name: "platform A", x: 500, y: 430, w: 210, h: 50 },
    { name: "platform B", x: 860, y: 330, w: 210, h: 50 },
    { name: "platform C", x: 1180, y: 420, w: 210, h: 50 },
    { name: "moving", x: 1450, y: 300, w: 90, h: 40, left: 1450, right: 1750, vx: 1 },
    { name: "platform D", x: 1950, y: 380, w: 210, h: 50 }
  ];
  var CAM_END = 2420, CAM_L = 120, CAM_R = 500;
  document.querySelectorAll('.demo[data-demo="camera"]').forEach(function (d) {
    d.innerHTML =
      '<div class="demo-cam"><div class="side">' +
      '<svg class="win" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 600"></svg>' +
      '<svg class="map" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 92"></svg></div>' +
      '<div class="side"><div class="ctrls"><button type="button" class="left">◀ hold</button><button type="button" class="right">hold ▶</button>' +
      '<button type="button" class="auto">Auto-run</button><button type="button" class="reset">Reset</button></div>' +
      '<div class="ctrls"><button type="button" class="mode on" data-m="shift">shift_world (2025)</button><button type="button" class="mode" data-m="cam">Camera (v2)</button></div>' +
      '<table class="dt full cam-t"></table><div class="note"></div></div></div>';
    var win = d.querySelector(".win"), map = d.querySelector(".map"), tab = d.querySelector(".cam-t"), note = d.querySelector(".note");
    var st, mode = "shift", dir = 0, auto = false, raf = null;
    function reset() {
      st = { px: 340, cam: 0, writes: 0, plat: CAM_PLAT.map(function (p) { return Object.assign({}, p); }) };
    }
    function step() {
      var go = auto ? 1 : dir;
      st.px += 6 * go;
      st.plat.forEach(function (p) { if (p.vx) { p.x += p.vx; if (p.x < p.left || p.x > p.right) p.vx *= -1; } });
      var before = st.cam;
      if (st.px + 40 - st.cam >= CAM_R) st.cam = st.px + 40 - CAM_R;
      if (st.px - st.cam <= CAM_L) st.cam = st.px - CAM_L;
      st.writes = st.cam !== before ? st.plat.length : 0;
      if (st.px > CAM_END) { auto = false; d.querySelector(".auto").classList.remove("on"); }
    }
    function draw() {
      var c = st.cam, g = '<rect width="800" height="600" fill="#1A2B4C"/>';
      st.plat.forEach(function (p) {
        g += '<rect x="' + (p.x - c) + '" y="' + p.y + '" width="' + p.w + '" height="' + p.h + '" fill="' + (p.vx ? "#F9A825" : "#5BBF7A") + '"/>';
        g += '<text x="' + (p.x - c + p.w / 2) + '" y="' + (p.y + p.h / 2 + 8) + '" text-anchor="middle" font-size="22" fill="#1A2B4C">' + p.name.replace("platform ", "") + "</text>";
      });
      g += '<rect x="' + (st.px - c) + '" y="540" width="40" height="60" fill="#E0006C"/>';
      g += '<line x1="' + CAM_L + '" y1="0" x2="' + CAM_L + '" y2="600" stroke="#FFFFFF" stroke-dasharray="8 8" opacity=".45"/>' +
        '<line x1="' + CAM_R + '" y1="0" x2="' + CAM_R + '" y2="600" stroke="#FFFFFF" stroke-dasharray="8 8" opacity=".45"/>' +
        '<text x="' + (CAM_L + 6) + '" y="30" font-size="20" fill="#FFFFFF" opacity=".7">x = 120</text><text x="' + (CAM_R + 6) + '" y="30" font-size="20" fill="#FFFFFF" opacity=".7">x = 500</text>' +
        '<text x="780" y="584" text-anchor="end" font-size="22" fill="#FFFFFF" opacity=".8">the window (800 × 600)</text>';
      win.innerHTML = g;
      var k = 0.2, m = '<rect width="560" height="92" rx="6" fill="#F5F7FA" stroke="#D0D7E2"/>';
      st.plat.forEach(function (p) { m += '<rect x="' + (10 + p.x * k) + '" y="' + (p.y * k * 0.6 + 6) + '" width="' + p.w * k + '" height="' + Math.max(3, p.h * k * 0.6) + '" fill="' + (p.vx ? "#F9A825" : "#5BBF7A") + '"/>'; });
      m += '<rect x="' + (10 + st.px * k) + '" y="70" width="8" height="12" fill="#E0006C"/>';
      m += '<line x1="' + (10 + CAM_END * k) + '" y1="4" x2="' + (10 + CAM_END * k) + '" y2="88" stroke="#5F6368" stroke-dasharray="3 3"/><text x="' + (6 + CAM_END * k) + '" y="14" text-anchor="end" font-size="10" fill="#5F6368">end</text>';
      m += '<rect x="' + (10 + c * k) + '" y="2" width="' + 800 * k + '" height="88" fill="none" stroke="#E0006C" stroke-width="2.5" rx="3"/>';
      m += '<text x="' + (14 + c * k) + '" y="86" font-size="10" fill="#E0006C">camera</text>';
      map.innerHTML = m;
      var shift = mode === "shift", ws = -c;
      function row(name, world, drawn, hot) {
        var stored = shift ? drawn : world;
        return "<tr" + (hot ? ' class="hot"' : "") + "><td>" + name + "</td><td><b>" + Math.round(stored) + "</b></td><td>" + Math.round(drawn) + "</td></tr>";
      }
      var h = "<tr><th></th><th>stored <code>rect.x</code></th><th>drawn at x</th></tr>";
      h += row("player", st.px, st.px - c, true);
      st.plat.forEach(function (p) { h += row(p.name, p.x, p.x - c); });
      h += shift ? '<tr class="sum"><td><code>world_shift</code></td><td colspan="2"><b>' + ws + "</b></td></tr>" +
        '<tr class="sum"><td><code>rect.x + world_shift</code></td><td colspan="2"><b>' + (st.px - c + ws) + "</b> &nbsp;<span class=\"muted\">(the 2025 end-of-level test; the player's world x is " + st.px + ")</span></td></tr>"
        : '<tr class="sum"><td><code>camera.x</code></td><td colspan="2"><b>' + c + "</b> &nbsp;<span class=\"muted\">(the only number that scrolls)</span></td></tr>";
      tab.innerHTML = h;
      note.innerHTML = shift
        ? "Scrolling writes <b>" + st.writes + "</b> platform rects this frame. Every stored <code>rect.x</code> is a <i>screen</i> position, so world positions must be rebuilt from <code>world_shift</code>."
        : "Scrolling writes <b>one</b> number, <code>camera.x</code>. Stored rects are <i>world</i> positions and never change when the view moves; only <code>draw</code> subtracts <code>camera.x</code>.";
    }
    function loop() { step(); draw(); raf = requestAnimationFrame(loop); }
    function hold(cls, v) {
      var b = d.querySelector(cls);
      b.addEventListener("pointerdown", function (e) { e.stopPropagation(); dir = v; b.classList.add("on"); });
      ["pointerup", "pointerleave", "pointercancel"].forEach(function (t) { b.addEventListener(t, function () { if (dir === v) dir = 0; b.classList.remove("on"); }); });
      b.addEventListener("click", function (e) { e.stopPropagation(); });
    }
    hold(".left", -1); hold(".right", 1);
    d.querySelector(".auto").addEventListener("click", function (e) { e.stopPropagation(); auto = !auto; this.classList.toggle("on", auto); });
    d.querySelector(".reset").addEventListener("click", function (e) { e.stopPropagation(); reset(); auto = false; d.querySelector(".auto").classList.remove("on"); draw(); });
    d.querySelectorAll(".mode").forEach(function (b) {
      b.addEventListener("click", function (e) {
        e.stopPropagation(); mode = b.getAttribute("data-m");
        d.querySelectorAll(".mode").forEach(function (o) { o.classList.toggle("on", o === b); });
        draw();
      });
    });
    window.addEventListener("beforeprint", function () {
      if (raf) cancelAnimationFrame(raf); raf = null;
      reset(); auto = false; dir = 1;
      for (var i = 0; i < 200; i++) step();
      dir = 0; draw();
    });
    window.addEventListener("afterprint", function () { if (!raf) loop(); });
    reset(); loop();
  });
})();
