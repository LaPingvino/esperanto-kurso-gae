"""python content/builder/ciutage.py content/builder

Writes 80-ciutage.json: everyday situations past A2 (docs/GAPS.md, gap 7),
B1-B2. Self-written: one reading or dialogue per situation (series
"ciutagaj-situacioj"), each with its own series of checkable exercises
(fill-in and multiple choice) under it (series_parent). Starting levels are
honest guesses at the middle of B1 or B2; Glicko settles them."""
import hashlib, json, os, sys

OUT = sys.argv[1]
SELF = "esperanto-kurso.net (konstruanto)"
MID = {"B1": 1500, "B2": 1700}
SERIES, LABEL = "ciutagaj-situacioj", "Ĉiutagaj situacioj (B1–B2)"


def place(slug, opts):
    """Correct option first in the source; put it at a fixed, slug-derived index."""
    k = int(hashlib.sha256(slug.encode()).hexdigest(), 16) % len(opts)
    o = opts[1:]
    o.insert(k, opts[0])
    return o, k


items = []
order = 0


def situation(slug, level, title, text, tags, label, exs):
    """A reading and, under it, its exercises (series SLUG-ekz)."""
    global order
    order += 1
    assert "___" not in text
    items.append({"slug": slug, "type": "reading", "rating": MID[level],
                  "content": {"title": title, "text": text.strip()},
                  "tags": ["legado", "ĉiutaga-vivo"] + tags, "source": SELF,
                  "series_slug": SERIES, "series_order": order, "series_label": LABEL})
    series = slug + "-ekz"
    low = text.lower()
    for n, e in enumerate(exs, 1):
        es = f"{series}-{n:02d}"
        if e[0] == "mc":
            _, q, opts = e
            assert 3 <= len(opts) <= 6 and len({o.strip().lower() for o in opts}) == len(opts), es
            o, k = place(es, list(opts))
            c, typ = {"question": q, "options": o, "correct_index": k}, "multiplechoice"
        else:
            _, q, a, hint = e
            assert q.count("___") == 1 and "____" not in q and " " not in a.strip() and a.strip(), es
            if "el la teksto" in hint:
                assert a.lower() in low, (es, a)
            c, typ = {"question": q, "answer": a, "hint": hint}, "fillin"
        items.append({"slug": es, "type": typ, "rating": MID[level] - 40 + (n % 5) * 20, "content": c,
                      "tags": ["ĉiutaga-vivo", "kompreno"] + tags + ["plenigi" if typ == "fillin" else "elekti"],
                      "source": SELF, "series_slug": series, "series_order": n,
                      "series_label": "Ekzercoj: " + label, "series_parent": slug})


# ---------------------------------------------------------------- health
situation("ciutage-kuracisto", "B1", "Ĉe la kuracisto", """
Kuracisto: Bonan tagon, sinjorino Kovač. Sidiĝu, mi petas. Kio kondukas vin al mi?
Paciento: Bonan tagon, doktoro. Jam de kvin tagoj mi havas doloron en la gorĝo, kaj ekde hieraŭ ankaŭ febron.
Kuracisto: Kiom alta estas la febro?
Paciento: Hieraŭ vespere la termometro montris preskaŭ tridek naŭ gradojn.
Kuracisto: Ĉu vi tusas?
Paciento: Jes, precipe nokte. Pro tio mi apenaŭ dormas.
Kuracisto: Bonvolu malfermi la buŝon kaj diri „a“… Jes, via gorĝo estas ruĝa kaj iom ŝvelinta. Nun mi aŭskultos viajn pulmojn. Profunde enspiru… kaj elspiru. Bone, la pulmoj sonas normale.
Paciento: Ĉu estas io grava?
Kuracisto: Ne, ŝajnas esti ordinara virusa infekto. Antibiotikoj ne helpas kontraŭ virusoj, do mi ne preskribos ilin. Ripozu kelkajn tagojn, trinku multe da teo aŭ varma akvo, kaj prenu ion kontraŭ la febro, se ĝi superas tridek ok gradojn.
Paciento: Ĉu mi rajtas iri al la laboro?
Kuracisto: Prefere ne ĝis la fino de la semajno. Mi donos al vi atestilon pri malsano por via laborejo. Se post tri tagoj la febro ne malaltiĝos, aŭ se vi spiros malfacile, telefonu al mi tuj.
Paciento: Dankon, doktoro.
Kuracisto: Ne dankinde. Resaniĝu baldaŭ!
""", ["sano"], "Ĉe la kuracisto", [
    ("mc", "Kial sinjorino Kovač venis al la kuracisto?", [
        "Ĉar ŝi havas doloron en la gorĝo kaj febron", "Ĉar ŝi rompis la brakon",
        "Ĉar ŝi bezonas novajn okulvitrojn", "Ĉar ŝia infano estas malsana"]),
    ("mc", "Kial la kuracisto ne preskribas antibiotikojn?", [
        "Ĉar temas pri virusa infekto, kaj antibiotikoj ne helpas kontraŭ virusoj",
        "Ĉar ili estas tro multekostaj", "Ĉar la paciento ne volas ilin", "Ĉar la apoteko estas fermita"]),
    ("mc", "Kion la paciento ricevos por sia laborejo?", [
        "Atestilon pri malsano", "Recepton por antibiotikoj", "Fakturon de la kuracisto", "Leteron de la apoteko"]),
    ("fi", "Via gorĝo estas ruĝa kaj iom ___. (ŝvel-)", "ŝvelinta", "aktiva participo, pasinteco"),
    ("fi", "Mi havas ___ en la gorĝo: mi apenaŭ povas gluti.", "doloron", "dolor-; objekto de „havas“"),
    ("fi", "Se post tri tagoj la febro ne ___, telefonu al mi. (alt-)", "malaltiĝos", "mal- + alt- + -iĝ-; estonteco"),
    ("fi", "La kuracisto ne ___ antibiotikojn, ĉar ili ne helpas kontraŭ virusoj. (preskrib-)", "preskribis", "pasinteco"),
    ("mc", "Kion signifas „Resaniĝu baldaŭ!“?", [
        "Mi deziras, ke vi baldaŭ denove estu sana", "Revenu baldaŭ al mi",
        "Vi baldaŭ denove malsaniĝos", "Prenu baldaŭ la medikamenton"]),
])

situation("ciutage-apoteko", "B1", "En la apoteko", """
Apotekistino: Bonan matenon. Kiel mi povas helpi vin?
Tomaso: Bonan matenon. Mi havas recepton de mia kuracisto.
Apotekistino: Dankon… Jes, ni havas tiun medikamenton. Ĉu vi jam antaŭe prenis ĝin?
Tomaso: Ne, estas la unua fojo.
Apotekistino: Do atentu: prenu unu tablojdon tri fojojn tage, ĉiam post manĝo, dum sep tagoj. Ne ĉesu pli frue, eĉ se vi fartos pli bone.
Tomaso: Ĉu mi rajtas trinki alkoholon dum tiu tempo?
Apotekistino: Prefere ne. Kaj la medikamento povas igi vin dormema, do ne stiru aŭton, se vi sentas vin laca.
Tomaso: Komprenite. Mi bezonas ankaŭ ion kontraŭ kapdoloro. Ĉu por tio mi bezonas recepton?
Apotekistino: Ne, tiujn tablojdojn ni vendas libere. Sed ne prenu ilin samtempe kun la alia medikamento: atendu almenaŭ du horojn inter ili. Ĉio estas skribita ankaŭ en la uzinstrukcio en la skatoleto.
Tomaso: Kiom mi pagu?
Apotekistino: Por la medikamento laŭ recepto vi pagas nur kvin eŭrojn; la reston pagas via sanasekuro. La tablojdoj kontraŭ kapdoloro kostas tri eŭrojn kaj kvindek cendojn. Entute ok eŭrojn kaj kvindek cendojn.
Tomaso: Ĉu mi povas pagi per karto?
Apotekistino: Kompreneble… Jen via kvitanco. Resaniĝu!
""", ["sano"], "En la apoteko", [
    ("mc", "Kiel Tomaso prenu la medikamenton laŭ recepto?", [
        "Unu tablojdon tri fojojn tage post manĝo, dum sep tagoj", "Du tablojdojn matene, dum tri tagoj",
        "Unu tablojdon vespere, ĝis li fartos pli bone", "Tiom, kiom li volas"]),
    ("mc", "Kial li ne stiru aŭton, se li sentas sin laca?", [
        "Ĉar la medikamento povas igi lin dormema", "Ĉar li ne havas stirpermesilon",
        "Ĉar li trinkis alkoholon", "Ĉar la apoteko estas malproksime"]),
    ("mc", "Kiom Tomaso pagas entute?", [
        "Ok eŭrojn kaj kvindek cendojn", "Kvin eŭrojn", "Tri eŭrojn kaj kvindek cendojn", "Nenion"]),
    ("fi", "La apotekistino donis al li la medikamenton kaj la ___ — paperon, kiu montras, ke li pagis.", "kvitancon", "kvitanc-; objekto"),
    ("fi", "Por iuj medikamentoj oni bezonas ___ de kuracisto.", "recepton", "recept-; objekto de „bezonas“"),
    ("fi", "La medikamento povas igi vin ___, do ne stiru aŭton.", "dormema", "dorm- + -em-; a-vorto"),
    ("fi", "Ne ___ preni la medikamenton pli frue, eĉ se vi fartos pli bone.", "ĉesu", "ĉes-; u-modo"),
    ("mc", "Kio estas „sanasekuro“?", [
        "Sistemo, kiu pagas la kostojn de kuracado aŭ parton de ili", "Speciala medikamento",
        "Ĉambro en malsanulejo", "Ekzameno ĉe la kuracisto"]),
])

# ---------------------------------------------------------------- work
situation("ciutage-laborintervjuo", "B2", "Laborintervjuo", """
Marta Ferreira kandidatiĝis por la posteno de projektestro en firmao, kiu organizas kongresojn. Sinjoro Lindqvist intervjuas ŝin.

Lindqvist: Bonvenon, sinjorino Ferreira. Dankon, ke vi venis. Ĉu vi facile trovis nin?
Marta: Jes, dankon, la priskribo en via retmesaĝo estis tre klara.
Lindqvist: Bone. Por komenci, rakontu iom pri vi kaj pri tio, kial vi kandidatiĝis por ĉi tiu posteno.
Marta: Volonte. Mi studis turismon kaj dum la lastaj kvar jaroj laboris en vojaĝagentejo, kie mi respondecis pri grupvojaĝoj. Mi organizis ĉion: de la flugoj ĝis la gvidistoj surloke. Mi ŝatas tiun laboron, sed mi sentas, ke mi jam lernis tie, kion mi povis. Kongresoj kun centoj da partoprenantoj el multaj landoj estus por mi la sekva paŝo.
Lindqvist: Kiun malfacilaĵon en via nuna laboro vi plej bone memoras, kaj kiel vi solvis ĝin?
Marta: Antaŭ du jaroj, tagon antaŭ la foriro de grupo de kvardek personoj, la hotelo nuligis nian mendon pro akvodamaĝo. En unu posttagmezo mi trovis du aliajn hotelojn proksime unu al la alia, informis ĉiujn vojaĝantojn kaj reorganizis la busojn. Neniu el la grupo perdis eĉ unu tagon de la vojaĝo.
Lindqvist: Impone. Kaj kio estas, laŭ vi, via malforta flanko?
Marta: Mi emas fari tro multe mem, anstataŭ doni taskojn al aliaj. Mi laboras pri tio: en la lasta jaro mi gvidis teamon de tri kolegoj kaj lernis pli fidi ilin.
Lindqvist: Ni ofte laboras ankaŭ vespere kaj dum semajnfinoj, precipe en la semajnoj antaŭ kongreso. Ĉu tio estus problemo por vi?
Marta: Ne, mi kutimas al tio. Mi nur ŝatus scii, ĉu tiuj horoj estas kompensataj per libertempo.
Lindqvist: Jes, ĉiu kroma horo estas kompensata. Ĉu vi havas demandojn al ni?
Marta: Jes: kiel aspektus mia unua monato ĉe vi, kaj kiam vi decidos?
Lindqvist: La unuan monaton vi laborus kune kun nia nuna projektestro, kiu baldaŭ emeritiĝos. Ni decidos antaŭ la fino de la venonta semajno kaj informos vin retpoŝte.
Marta: Dankon pro via tempo. Mi esperas baldaŭ ricevi vian respondon.
""", ["laboro"], "Laborintervjuo", [
    ("mc", "Kial Marta volas forlasi sian nunan laboron?", [
        "Ĉar ŝi sentas, ke ŝi jam lernis tie, kion ŝi povis, kaj serĉas la sekvan paŝon",
        "Ĉar ŝi ne ŝatas vojaĝi", "Ĉar oni maldungis ŝin", "Ĉar la salajro estas tro malalta"]),
    ("mc", "Kio okazis antaŭ du jaroj?", [
        "La hotelo nuligis la mendon tagon antaŭ la foriro de grupo", "Flugo de grupo estis nuligita pro neĝo",
        "Buso paneis survoje", "Gvidisto ne venis al la flughaveno"]),
    ("mc", "Kiun malfortan flankon Marta nomas?", [
        "Ŝi emas fari tro multe mem anstataŭ doni taskojn al aliaj", "Ŝi ofte malfruas",
        "Ŝi ne parolas fremdajn lingvojn", "Ŝi ne ŝatas labori en teamo"]),
    ("mc", "Kiu demando de kandidato estas ĝentila kaj taŭga ĉe la fino de intervjuo?", [
        "Kiam vi planas decidi?", "Kial vi tiel longe parolis?",
        "Ĉu mi vere devos labori vespere?", "Kiom vi mem gajnas?"]),
    ("fi", "Mi ___ por la posteno de projektestro. (kandidat-)", "kandidatiĝis", "kandidat- + -iĝ-; pasinteco"),
    ("fi", "La hotelo ___ nian mendon pro akvodamaĝo. (nul-)", "nuligis", "nul- + -ig-; pasinteco"),
    ("fi", "Ĉiu kroma horo estas ___ per libertempo. (kompens-)", "kompensata", "pasiva participo, nuno"),
    ("fi", "Nia nuna projektestro baldaŭ ___: post multaj jaroj li ĉesos labori. (emerit-)", "emeritiĝos", "emerit- + -iĝ-; estonteco"),
    ("mc", "Kion signifas „Mi esperas baldaŭ ricevi vian respondon“ ĉe la fino de intervjuo aŭ letero?", [
        "Mi esperas, ke vi baldaŭ kontaktos min kun respondo", "Mi esperas, ke vi parolos pli laŭte",
        "Mi jam aŭdis multon pri vi", "Mi ne volas plu aŭdi de vi"]),
])

situation("ciutage-oficejo", "B1", "En la oficejo", """
Jana: Saluton, Karlo! Ĉu vi havas momenton?
Karlo: Jes, kio okazis?
Jana: La presilo denove ne funkcias. Ĝi montras, ke mankas papero, sed la paperujo estas plena.
Karlo: Tio okazis ankaŭ pasintsemajne. Provu malŝalti ĝin kaj post minuto denove ŝalti ĝin. Se tio ne helpos, skribu al la teknika servo; ilia adreso estas en la intraneto.
Jana: Bone, mi provos. Ha, kaj alia afero: ĉu vi scias, ke la kunsido de lundo estas prokrastita?
Karlo: Ne, mi ne sciis. Ĝis kiam?
Jana: Ĝis merkredo je la deka. La estrino estos ĉe kliento lunde.
Karlo: Domaĝe, merkrede matene mi havas alian rendevuon. Mi devos ŝanĝi ĝin. Ĉu vi bonvolus sendi al mi la tagordon, kiam vi havos ĝin?
Jana: Kompreneble. Kaj ĉu vi jam finis la raporton por la kliento el Lyon? La limdato estas vendredo.
Karlo: Preskaŭ. Mankas al mi nur la datumoj de la lasta monato. Ĉu vi havas ilin?
Jana: Jes, ili estas en la komuna dosierujo, en la dosiero „oktobro“. Mi metis ilin tien hieraŭ.
Karlo: Bonege, dankon! Tiam mi povos sendi la raporton jam morgaŭ.
Jana: Perfekte. Ĉu ni tagmanĝos kune?
Karlo: Volonte, sed ne antaŭ la unua: ĝis tiam mi havas telefonan kunvenon.
""", ["laboro"], "En la oficejo", [
    ("mc", "Kion Karlo konsilas fari kun la presilo unue?", [
        "Malŝalti ĝin kaj post minuto denove ŝalti ĝin", "Meti pli da papero en ĝin",
        "Aĉeti novan presilon", "Telefoni al la estrino"]),
    ("mc", "Kial la kunsido de lundo estas prokrastita?", [
        "Ĉar la estrino estos ĉe kliento lunde", "Ĉar Karlo havas alian rendevuon",
        "Ĉar la presilo ne funkcias", "Ĉar lundo estas festotago"]),
    ("fi", "La kunsido de lundo estas ___ ĝis merkredo. (prokrast-)", "prokrastita", "pasiva participo, pasinteco"),
    ("fi", "Ĉu vi bonvolus sendi al mi la ___ de la kunsido — la liston de la temoj, pri kiuj ni parolos?", "tagordon", "tag- + ord- + -o; objekto"),
    ("fi", "La ___ por la raporto estas vendredo: ni devas fini ĝin ĝis tiam.", "limdato", "lim- + dat- + -o"),
    ("mc", "Kie troviĝas la datumoj de la lasta monato?", [
        "En la komuna dosierujo, en la dosiero „oktobro“", "En la retpoŝto de la estrino",
        "Sur la skribotablo de Karlo", "En la paperujo de la presilo"]),
    ("mc", "Kiel oni ĝentile petas kolegon pri io?", [
        "Ĉu vi bonvolus sendi al mi la tagordon?", "Sendu la tagordon tuj!",
        "Vi devas sendi la tagordon.", "Kial vi ankoraŭ ne sendis la tagordon?"]),
    ("fi", "Bonvolu ___ la presilon, antaŭ ol vi foriros vespere. (ŝalt-)", "malŝalti", "mal- + ŝalt-; i-formo"),
])

situation("ciutage-retletero-kolego", "B1", "Retletero al kolego", """
Temo: Via helpo pri la prezento

Kara Sanjo,

mi esperas, ke vi bone fartas kaj ke via ferio en Kroatio estis agrabla.

Mi skribas al vi, ĉar venontan ĵaŭdon mi devos prezenti nian novan projekton al la tuta sekcio, kaj mi ŝatus peti vian helpon. Vi pli bone konas la buĝeton ol mi, do mi pensis, ke vi eble povus kontroli la lastajn du lumbildojn. Mi aldonis la dosieron al ĉi tiu mesaĝo.

Se vi havas tempon, ni povus renkontiĝi mardon posttagmeze por trarigardi ĝin kune; duonhoro sufiĉos. Se mardo ne konvenas al vi, simple proponu alian tempon.

Krome: Petra demandis min, ĉu vi ankoraŭ havas la ŝlosilon de la kunvenejo. Ŝi bezonos ĝin lunde.

Antaŭdankon, kaj ĝis baldaŭ!

Amike,
Lea

— — —

Kara Lea,

dankon pro via mesaĝo. Jes, la ferio estis bonega, kvankam iom tro mallonga!

Kompreneble mi helpos. Mi jam trarigardis la lumbildojn: ili estas klaraj, nur en la lasta tabelo la sumo ne kongruas kun la nombroj supre. Mi supozas, ke mankas la kostoj de oktobro. Mardo je la dua konvenas al mi.

La ŝlosilon mi redonis al Petra jam hieraŭ; eble ŝi ankoraŭ ne rimarkis ĝin sur sia skribotablo.

Ĝis mardo,
Sanjo
""", ["laboro", "letero"], "Retletero al kolego", [
    ("mc", "Kial Lea skribas al Sanjo?", [
        "Ŝi petas lin kontroli la lumbildojn pri la buĝeto antaŭ ŝia prezento", "Ŝi invitas lin al festo",
        "Ŝi plendas pri lia laboro", "Ŝi volas scii, kiel estis lia ferio en Kroatio"]),
    ("mc", "Kion Sanjo trovis en la lumbildoj?", [
        "En la lasta tabelo la sumo ne kongruas kun la nombroj supre", "La lumbildoj estas tro longaj",
        "Mankas la titolo", "Nenion, ĉio estas en ordo"]),
    ("mc", "Kiu fino taŭgas por amika letero al kolego?", [
        "Amike, Lea", "Kun profunda respekto, Lea", "Via humila servanto, Lea", "Adiaŭ por ĉiam, Lea"]),
    ("fi", "___ pro via helpo! — tiel oni dankas anticipe, antaŭ ol oni ricevas la helpon.", "Antaŭdankon", "antaŭ- + dank- + -o + -n"),
    ("fi", "Mi ___ la dosieron al ĉi tiu mesaĝo. (aldon-)", "aldonis", "pasinteco"),
    ("fi", "Se mardo ne ___ al vi, proponu alian tempon. (konven-)", "konvenas", "nuno"),
    ("fi", "En la lasta tabelo la sumo ne ___ kun la nombroj supre. (kongru-)", "kongruas", "nuno"),
    ("mc", "Kie verŝajne estas la ŝlosilo de la kunvenejo?", [
        "Sur la skribotablo de Petra", "Ĉe Sanjo hejme", "Ĉe Lea", "En la kunvenejo mem"]),
])

# ---------------------------------------------------------------- travel
situation("ciutage-stacidomo", "B1", "En la stacidomo", """
Miguel: Pardonu, mi devas iri al Groningen. La trajno de la 14:12 ne aperas sur la ekrano. Ĉu ĝi estas nuligita?
Oficisto: Momenton… Jes, bedaŭrinde ĝi ne veturas hodiaŭ pro laboroj ĉe la fervojo. Sed vi havas alian eblecon: prenu la trajnon de la 14:40 ĝis Zwolle, kaj tie ŝanĝu trajnon.
Miguel: Kiom longe mi devos atendi en Zwolle?
Oficisto: Nur dek minutojn; la konekta trajno foriras de kajo tri. Vi alvenos en Groningen je la 16:05.
Miguel: Ĉu mia bileto validas ankaŭ por tiu vojo?
Oficisto: Jes. Ĉar via trajno estis nuligita, via bileto validas hodiaŭ por ĉiu trajno ĝis Groningen. Nur montru ĝin al la konduktoro, se li demandos.
Miguel: Bone. Kaj ĉu ie ĉi tie mi povas aĉeti ion por manĝi dum la vojaĝo?
Oficisto: Jes, estas kafejo apud la ĉefa enirejo, maldekstre de la biletvendejo.
Miguel: Kaj de kiu kajo foriras la trajno al Zwolle?
Oficisto: De kajo sep. Sed atentu: foje la kajo ŝanĝiĝas en la lasta momento, do rigardu la ekranon, antaŭ ol vi iros tien.
Miguel: Dankon pro via helpo!
Oficisto: Ne dankinde. Bonan vojaĝon!
""", ["vojaĝo"], "En la stacidomo", [
    ("mc", "Kial la trajno de la 14:12 ne veturas?", [
        "Pro laboroj ĉe la fervojo", "Pro striko", "Pro neĝo", "Ĉar la konduktoro malsaniĝis"]),
    ("mc", "Kion Miguel devas fari en Zwolle?", [
        "Ŝanĝi trajnon", "Aĉeti novan bileton", "Atendi du horojn", "Preni buson"]),
    ("mc", "Kial lia bileto validas ankaŭ por la alia trajno?", [
        "Ĉar lia trajno estis nuligita", "Ĉar li pagis pli", "Ĉar estas dimanĉo", "Ĉar la konduktoro konas lin"]),
    ("fi", "La konekta trajno foriras de ___ tri.", "kajo", "vorto el la teksto: la loko, kie oni eniras la trajnon"),
    ("fi", "Mia trajno estas ___, do mi prenos alian. (nul-)", "nuligita", "nul- + -ig-; pasiva participo, pasinteco"),
    ("fi", "La ___ kontrolas la biletojn en la trajno.", "konduktoro", "persono en la trajno; vorto el la teksto"),
    ("fi", "Rigardu la ekranon, ___ ol vi iros al la kajo.", "antaŭ", "tempa vorto kun „ol“"),
    ("mc", "Kion la oficisto konsilas fari, antaŭ ol iri al la kajo?", [
        "Rigardi la ekranon, ĉar la kajo povas ŝanĝiĝi", "Aĉeti novan bileton",
        "Demandi la konduktoron", "Iri tuj al kajo tri"]),
])

situation("ciutage-hotelo", "B1", "En la hotelo", """
Sinjorino Novak: Bonan vesperon. Mi havas rezervon je la nomo Novak, por tri noktoj.
Akceptisto: Bonan vesperon kaj bonvenon! Momenton… Jes, jen: unulita ĉambro kun duŝo, de hodiaŭ ĝis vendredo. Ĉu mi rajtas vidi vian pasporton aŭ identokarton?
Sinjorino Novak: Jen.
Akceptisto: Dankon. La matenmanĝo estas inkluzivita en la prezo; ĝi estas servata en la unua etaĝo de la sepa ĝis la deka. Jen via ŝlosilkarto: ĉambro 312, en la tria etaĝo. La lifto estas tie, dekstre.
Sinjorino Novak: Dankon. Ĉu estas sendrata reto en la ĉambroj?
Akceptisto: Jes, senpage. La pasvorto estas sur karteto en via ĉambro.

(Poste, telefone)

Sinjorino Novak: Saluton, ĉi tie Novak el ĉambro 312. Mi bedaŭras ĝeni vin, sed la hejtilo en mia ĉambro ne funkcias, kaj estas sufiĉe malvarme.
Akceptisto: Ho, mi tre bedaŭras. Mi tuj sendos iun por kontroli ĝin. Se oni ne povos ripari ĝin ankoraŭ ĉi-vespere, ni donos al vi alian ĉambron.
Sinjorino Novak: Dankon. Kaj ĉu mi povus ricevi plian kusenon?
Akceptisto: Kompreneble, oni alportos ĝin samtempe.

(La lastan matenon)

Sinjorino Novak: Bonan matenon. Mi foriras hodiaŭ. Ĉu mi povus lasi mian valizon ĉe vi ĝis la tria? Mia flugo estas nur vespere.
Akceptisto: Certe, ni gardos ĝin por vi. Kaj pro la ĝeno kun la hejtilo ni ne fakturis la unuan nokton. Jen la fakturo.
Sinjorino Novak: Tio estas tre afabla. Dankon pro ĉio!
""", ["vojaĝo"], "En la hotelo", [
    ("mc", "Kiam kaj kie estas servata la matenmanĝo?", [
        "De la sepa ĝis la deka, en la unua etaĝo", "De la sesa ĝis la oka, en la ĉambroj",
        "Nur sabate kaj dimanĉe", "Neniam: ĝi ne estas inkluzivita en la prezo"]),
    ("mc", "Kio ne funkciis en ŝia ĉambro?", ["La hejtilo", "La duŝo", "La lifto", "La sendrata reto"]),
    ("mc", "Kion la akceptisto proponas, se oni ne povos ripari la hejtilon?", [
        "Alian ĉambron", "Duonan prezon", "Pliajn kovrilojn", "Senpagan vespermanĝon"]),
    ("mc", "Kial la hotelo ne fakturis la unuan nokton?", [
        "Pro la ĝeno kun la hejtilo", "Ĉar ŝi estas ofta gasto",
        "Ĉar ŝi ne matenmanĝis", "Ĉar la ĉambro estis tro malgranda"]),
    ("fi", "La matenmanĝo estas ___ en la prezo: vi ne pagas krome por ĝi. (inkluziv-)", "inkluzivita", "pasiva participo, pasinteco"),
    ("fi", "Mi ___ ĝeni vin, sed la hejtilo ne funkcias. (bedaŭr-)", "bedaŭras", "nuno"),
    ("fi", "Ĉambro kun lito por unu persono estas ___ ĉambro.", "unulita", "unu + lit- + -a"),
    ("fi", "Ĉu mi povus ___ mian valizon ĉe vi ĝis la tria?", "lasi", "las-; i-formo"),
])

situation("ciutage-perdita-pakajxo", "B2", "La valizo ne alvenis", """
Oficistino: Bonan tagon. Kiel mi povas helpi?
Jakobo: Bonan tagon. Mi ĵus alvenis el Lisbono per la flugo TP 662, sed mia valizo ne aperis sur la bendo. Mi atendis ĝis la lasta valizo, kaj nun la bendo haltis.
Oficistino: Mi bedaŭras. Ĉu mi rajtas vidi vian enirkarton kaj la etikedon de via valizo? Ĝi estas kutime gluita sur la dorso de la enirkarto.
Jakobo: Jen ambaŭ.
Oficistino: Dankon… Laŭ nia sistemo, via valizo restis en Lisbono: oni ne sukcesis transŝarĝi ĝin, kiam vi ŝanĝis aviadilon. Ĝi verŝajne alvenos per la morgaŭa matena flugo.
Jakobo: Kaj kion mi faru ĝis tiam? Ĉiuj miaj vestaĵoj estas en ĝi, kaj morgaŭ posttagmeze mi havas gravan kunvenon.
Oficistino: Mi komprenas. Unue ni plenigos raporton pri la perdo. Priskribu, mi petas, vian valizon.
Jakobo: Ĝi estas malhelblua, mezgranda, kun radetoj kaj ruĝa rubando ĉe la tenilo.
Oficistino: Ĉu en ĝi estas valoraĵoj, ekzemple elektronikaj aparatoj aŭ medikamentoj?
Jakobo: Ne, nur vestaĵoj kaj libroj. Feliĉe mian tekkomputilon mi havas ĉe mi.
Oficistino: Bone. Ni liveros la valizon rekte al via hotelo, tuj kiam ĝi alvenos. Ĝis tiam vi rajtas aĉeti la plej necesajn aĵojn, ekzemple dentobroson kaj ĉemizon, kaj la aviadkompanio repagos ilin ĝis cent eŭroj. Konservu ĉiujn kvitancojn.
Jakobo: Kaj se la valizo tute ne alvenos?
Oficistino: Se post kvin tagoj ĝi ankoraŭ ne estos trovita, vi povos postuli kompenson. Jen la numero de via raporto; per ĝi vi povas sekvi la serĉadon en nia retejo.
Jakobo: Dankon. Mi esperas, ke mi ne bezonos ĝin.
""", ["vojaĝo"], "La valizo ne alvenis", [
    ("mc", "Kial la valizo de Jakobo ne alvenis?", [
        "Oni ne sukcesis transŝarĝi ĝin, kiam li ŝanĝis aviadilon, kaj ĝi restis en Lisbono",
        "Iu ŝtelis ĝin de la bendo", "Li forgesis ĝin hejme", "Ĝi estis tro peza por la flugo"]),
    ("mc", "Kiom la aviadkompanio repagos por necesaj aĉetoj?", [
        "Ĝis cent eŭroj", "La tutan sumon, kiom ajn ĝi estos", "Nenion", "Ĝis kvindek eŭroj"]),
    ("mc", "Kion Jakobo devas konservi?", [
        "Ĉiujn kvitancojn", "La valizon de alia pasaĝero", "La enirkarton de la oficistino", "La rubandon de la tenilo"]),
    ("mc", "Kiam li povos postuli kompenson?", [
        "Se post kvin tagoj la valizo ankoraŭ ne estos trovita", "Tuj, ĉe la giĉeto",
        "Nur se la valizo estis difektita", "Neniam"]),
    ("fi", "La valizo estas malhelblua, kun radetoj kaj ruĝa ___ ĉe la tenilo.", "rubando", "vorto el la teksto"),
    ("fi", "Ni ___ la valizon rekte al via hotelo, tuj kiam ĝi alvenos. (liver-)", "liveros", "estonteco"),
    ("fi", "Se post kvin tagoj ĝi ankoraŭ ne estos ___, vi povos postuli kompenson. (trov-)", "trovita", "pasiva participo, pasinteco, post „estos“"),
    ("fi", "Mian ___ mi havas ĉe mi: ĝi ne estis en la valizo.", "tekkomputilon", "tek- + komputil- + -o + -n; vorto el la teksto"),
    ("mc", "„Tuj kiam ĝi alvenos“ signifas:", [
        "Senprokraste, en la momento, kiam ĝi alvenos", "Eble iam, se ĝi alvenos",
        "Antaŭ ol ĝi alvenos", "Nur se ĝi alvenos rapide"]),
])

# ---------------------------------------------------------------- official letters
situation("ciutage-plendo", "B2", "Plenda letero", """
Al la klientservo de la retvendejo „Hejmo kaj Kuirejo“

Temo: Plendo pri difektita varo, mendo n-ro 48213

Estimataj sinjorinoj kaj sinjoroj,

la 3-an de novembro mi mendis ĉe vi kafmaŝinon (modelo K-200) kaj tuj pagis per bankkarto 129 eŭrojn. Laŭ via konfirmo, la varo devis alveni ene de tri labortagoj. Ĝi tamen alvenis nur la 14-an de novembro, do preskaŭ du semajnojn poste.

Malferminte la pakaĵon, mi konstatis, ke la akvujo de la maŝino estas fendita, kaj ke la maŝino tial ne estas uzebla. Mi aldonas du fotojn de la difekto kaj kopion de la fakturo.

La 15-an de novembro mi jam telefonis al via klientservo. Oni promesis al mi, ke kuriero forprenos la difektitan maŝinon ene de kelkaj tagoj, sed ĝis hodiaŭ neniu venis, kaj al mia retmesaĝo de la 20-a de novembro mi ricevis neniun respondon.

Mi do petas vin aŭ sendi al mi novan, nedifektitan maŝinon, aŭ repagi la tutan sumon de 129 eŭroj, ene de dek kvar tagoj post la ricevo de ĉi tiu letero. Se mi ne ricevos respondon ĝis tiam, mi turnos min al organizo por la protekto de konsumantoj.

Mi esperas, ke ni povos solvi la aferon rapide kaj amike.

Kun respektaj salutoj,
Anna Berg
""", ["oficiala-letero", "letero"], "Plenda letero", [
    ("mc", "Pri kio plendas Anna Berg?", [
        "Ke la kafmaŝino alvenis malfrue kaj difektita, kaj ke la firmao ne reagis",
        "Ke la kafmaŝino estas tro multekosta", "Ke ŝi ricevis malĝustan koloron", "Ke la kuriero estis malafabla"]),
    ("mc", "Kion ŝi postulas?", [
        "Novan, nedifektitan maŝinon aŭ la tutan sumon reen", "Duonan prezon kaj rabaton por la sekva mendo",
        "Ke la firmao publike pardonpetu", "Nur ke oni respondu al ŝia retmesaĝo"]),
    ("mc", "Kiu saluto taŭgas por la komenco de formala letero al nekonata firmao?", [
        "Estimataj sinjorinoj kaj sinjoroj,", "Saluton, karuloj!", "Hej, klientservo,", "Kara amiko,"]),
    ("mc", "Kiu frazo estas tro malĝentila por formala plendo?", [
        "Vi estas tute senkapablaj, kaj mi neniam plu aĉetos ĉe vi!", "Mi petas vin respondi ene de dek kvar tagoj.",
        "Mi aldonas du fotojn de la difekto.", "Mi esperas, ke ni povos solvi la aferon rapide."]),
    ("fi", "___ la pakaĵon, mi konstatis, ke la akvujo estas fendita. (malferm-)", "Malferminte", "e-participo, aktiva, pasinteco"),
    ("fi", "La maŝino ne estas ___: oni ne povas uzi ĝin. (uz-)", "uzebla", "uz- + -ebl- + -a"),
    ("fi", "Se mi ne ricevos respondon, mi ___ min al organizo por la protekto de konsumantoj. (turn-)", "turnos", "estonteco"),
    ("fi", "Mi petas vin ___ sendi novan maŝinon, aŭ repagi la tutan sumon.", "aŭ", "duobla konjunkcio „___ …, aŭ …“: unu el du eblecoj"),
    ("fi", "Kun respektaj ___,", "salutoj", "salut- + -o + -j: fino de formala letero"),
])

situation("ciutage-formala-peto", "B2", "Formala peto", """
Al la Fako pri Kulturo de la Urbodomo

Temo: Peto pri permeso uzi la Urban Parkon la 14-an de junio

Estimataj sinjorinoj kaj sinjoroj,

mi skribas al vi nome de la loka Esperanto-klubo „Verda Stelo“, kiu ekzistas en nia urbo jam de tridek jaroj. Okaze de nia jubileo ni planas organizi senpagan lingvofeston por ĉiuj loĝantoj de la urbo, kaj ni petas vian permeson uzi por tio la orientan parton de la Urba Parko, sabaton la 14-an de junio, de la deka ĝis la deksepa horo.

La programo konsistus el mallongaj lingvokursoj por komencantoj, kantoj el pluraj landoj kaj ludoj por infanoj. Ni atendus ĉirkaŭ ducent vizitantojn. Ni ne vendus alkoholon kaj ne uzus laŭtparolilojn post la deksesa horo. Niaj volontuloj zorgus pri la ordo kaj, post la fino, pri la purigado de la loko.

Ni petas vin ankaŭ informi nin, ĉu por tia aranĝo necesas aparta asekuro, kaj ĉu la urbo povus pruntedoni al ni dek tablojn kaj kelkajn benkojn.

Ni aldonas planon de la loko kaj la detalan programon. Por ĉiuj demandoj mi volonte estas je via dispono, telefone aŭ retpoŝte.

Antaŭdankon pro via atento. Ni esperas ricevi pozitivan respondon.

Kun respektaj salutoj,
Petro Jansen
prezidanto de la Esperanto-klubo „Verda Stelo“
""", ["oficiala-letero", "letero"], "Formala peto", [
    ("mc", "Kion la klubo petas de la urbo?", [
        "Permeson uzi parton de la Urba Parko por lingvofesto", "Monon por nova klubejo",
        "Permeson vendi alkoholon en la parko", "Ke la urbo mem organizu la feston"]),
    ("mc", "Kion la klubo promesas?", [
        "Ne vendi alkoholon, ne uzi laŭtparolilojn post la deksesa horo kaj purigi la lokon",
        "Pagi luprezon por la parko", "Fermi la parkon por aliaj vizitantoj", "Inviti la urbestron kiel parolanton"]),
    ("mc", "Kion la klubo krome demandas?", [
        "Ĉu necesas aparta asekuro, kaj ĉu la urbo povus prunti tablojn kaj benkojn", "Ĉu la urbestro venos",
        "Ĉu ili rajtas resti ĝis noktomezo", "Ĉu la urbo pagos la muzikistojn"]),
    ("fi", "Mi skribas al vi ___ de la loka Esperanto-klubo.", "nome", "nom- + -e: por iu alia, kiel ĝia reprezentanto"),
    ("fi", "___ de nia jubileo ni planas organizi lingvofeston.", "Okaze", "okaz- + -e"),
    ("fi", "Por ĉiuj demandoj mi volonte estas je via ___.", "dispono", "dispon- + -o; vorto el la teksto"),
    ("fi", "La programo ___ el lingvokursoj, kantoj kaj ludoj. (konsist-)", "konsistus", "us-modo: la festo okazos nur, se la urbo permesos"),
    ("mc", "Kial la letero diras „La programo konsistus …“ kaj ne „konsistos“?", [
        "Ĉar la festo okazos nur, se la urbo permesos ĝin", "Ĉar la festo jam okazis",
        "Ĉar la programo ne plaĉas al la aŭtoro", "Ĉar „konsistos“ ne estas ĝusta Esperanto"]),
    ("mc", "Kio estas „volontulo“?", [
        "Persono, kiu laboras senpage, laŭ sia propra volo", "Persono, kiu ĉiam volas ion",
        "Oficisto de la urbo", "Pagata gardisto"]),
])

# ---------------------------------------------------------------- discussion and argument
situation("ciutage-diskuto", "B2", "Konsenti kaj malkonsenti", """
En kunveno de la loĝantoj de kvartalo oni diskutas, ĉu la strato antaŭ la lernejo estu fermita por aŭtoj.

Ida: Do, la propono estas fermi la straton antaŭ la lernejo por aŭtoj matene, inter la sepa kaj duono kaj la naŭa. Kion vi opinias?
Bruno: Mi tute konsentas. Ĉiun matenon tie regas danĝera ĥaoso: gepatroj parkas sur la trotuaro, kaj la infanoj devas zigzagi inter la aŭtoj.
Carla: Mi komprenas vian zorgon, kaj mi konsentas, ke la situacio ne estas bona. Tamen mi dubas, ĉu fermo estas la plej bona solvo. Mia patrino loĝas en tiu strato kaj dependas de sia aŭto. Kiel ŝi eliros matene?
Bruno: Bona punkto. Sed oni povus fari escepton por la loĝantoj de la strato mem.
Carla: Tio eble funkcius. Ĉu vi scias, ĉu tio estas jure ebla?
Ida: Laŭ la urbodomo, jes: en aliaj kvartaloj oni jam faris tion.
Dario: Pardonu, ke mi interrompas, sed mi vidas la aferon alie. Se ni fermos tiun straton, la aŭtoj simple iros al la najbaraj stratoj, kaj tie la problemo nur kreskos.
Bruno: Mi ne tute konsentas kun vi. En Utrecht oni faris tion antaŭ du jaroj, kaj post kelkaj semajnoj pli da gepatroj komencis veni piede aŭ bicikle.
Dario: Eble, sed nia kvartalo ne estas Utrecht. Multaj gepatroj ĉi tie laboras malproksime kaj ne havas alian elekton.
Carla: Ĉu ni ne povus provi ĝin dum tri monatoj kaj poste kune taksi la rezultojn? Tiel ni ne decidus por ĉiam, sed ni vidus, kiu el ni pravas.
Dario: Nu, kontraŭ provo mi havas nenion. Se la najbaraj stratoj vere ne suferos, mi volonte ŝanĝos mian opinion.
Ida: Bone. Mi proponas, ke ni voĉdonu pri trimonata provo.
""", ["diskuto", "argumentado"], "Konsenti kaj malkonsenti", [
    ("mc", "Kiun argumenton Bruno uzas por fermi la straton?", [
        "Ke matene antaŭ la lernejo regas danĝera ĥaoso, kun aŭtoj sur la trotuaro", "Ke aŭtoj estas tro multekostaj",
        "Ke la lernejo baldaŭ estos fermita", "Ke la urbodomo postulas tion"]),
    ("mc", "Kion timas Dario?", [
        "Ke la aŭtoj iros al la najbaraj stratoj, kaj tie la problemo kreskos", "Ke la infanoj ne plu venos al la lernejo",
        "Ke lia patrino ne povos eliri", "Ke la provo kostos tro multe"]),
    ("mc", "Kian kompromison proponas Carla?", [
        "Provi la fermon dum tri monatoj kaj poste taksi la rezultojn", "Fermi la straton nur dimanĉe",
        "Konstrui novan parkejon", "Fari nenion"]),
    ("mc", "Kiu frazo esprimas malkonsenton ĝentile?", [
        "Mi komprenas vian zorgon, tamen mi dubas, ĉu tio estas la plej bona solvo.", "Vi tute ne komprenas la aferon.",
        "Tio estas stulta ideo.", "Ne parolu, se vi nenion scias."]),
    ("mc", "Kiu frazo esprimas plenan konsenton?", [
        "Mi tute konsentas.", "Mi ne tute konsentas.", "Mi dubas pri tio.", "Tio eble funkcius."]),
    ("fi", "Pardonu, ke mi ___, sed mi vidas la aferon alie. (interromp-)", "interrompas", "nuno"),
    ("fi", "Ni provu dum tri monatoj, kaj poste ni vidos, kiu el ni ___.", "pravas", "prav-; nuno: havi la ĝustan opinion"),
    ("fi", "Se la najbaraj stratoj vere ne suferos, mi volonte ___ mian opinion. (ŝanĝ-)", "ŝanĝos", "estonteco"),
    ("fi", "Mi vidas la aferon ___: mi havas alian opinion.", "alie", "ali- + -e"),
])

situation("ciutage-argumento", "B2", "Ĉu kvar labortagoj sufiĉas?", """
Ĉiam pli da firmaoj provas semajnon de kvar labortagoj, kun la sama salajro. Ĉu tio estas bona ideo? Laŭ mi, jes, almenaŭ por multaj profesioj. Mi havas tri kialojn.

Unue, homoj, kiuj havas pli da libera tempo, estas malpli lacaj kaj pli sanaj. Ili malpli ofte malsaniĝas, kaj tial ili malpli ofte forestas de la laboro. Tio gravas ne nur por ili mem, sed ankaŭ por la firmaoj.

Due, oni ne nepre laboras pli bone, se oni laboras pli longe. Kiu sidas ok horojn ĉe la skribotablo, tiu ne estas produktiva dum ĉiuj ok. Pluraj provoj montris, ke en kvar tagoj oni povas fari preskaŭ la saman laboron, se oni malŝparas malpli da tempo en senutilaj kunsidoj.

Trie, la kroma libera tago donas al homoj tempon por siaj familioj, por volontula laboro aŭ por lerni ion novan, ekzemple lingvon.

Kompreneble, ne ĉiu laboro taŭgas por tio. Malsanulejo aŭ buso ne povas simple halti unu tagon semajne; tie oni bezonus pli da dungitoj, kaj tio kostas monon. Oni do ne povas trudi la saman modelon al ĉiuj.

Tamen tio ne estas kialo por ne provi. Kie la laboro permesas tion, la firmaoj provu dum unu jaro, kaj poste ili decidu laŭ la rezultoj, ne laŭ la kutimo. Eĉ se la provo malsukcesos, ni almenaŭ scios kial.

Konklude: semajno de kvar tagoj ne estas solvo por ĉio, sed por multaj ĝi estus paŝo al pli sana kaj pli feliĉa vivo.
""", ["diskuto", "argumentado", "laboro"], "Ĉu kvar labortagoj sufiĉas?", [
    ("mc", "Kio estas la ĉefa opinio de la aŭtoro?", [
        "Ke por multaj profesioj semajno de kvar labortagoj estus bona", "Ke ĉiuj firmaoj devas tuj enkonduki kvar labortagojn",
        "Ke kvar labortagoj estas malbona ideo", "Ke oni laboru pli longe"]),
    ("mc", "Kiun kontraŭargumenton la aŭtoro mem mencias?", [
        "Ke ne ĉiu laboro taŭgas, ekzemple en malsanulejo aŭ en buso", "Ke homoj ne volas pli da libera tempo",
        "Ke la salajroj fariĝus tro altaj", "Ke lingvolernado estas senutila"]),
    ("mc", "Per kiu vorto oni enkondukas la lastan, resuman parton de argumenta teksto?", [
        "Konklude", "Unue", "Ekzemple", "Tamen"]),
    ("mc", "„Eĉ se la provo malsukcesos, ni almenaŭ scios kial.“ Kion signifas „eĉ se“?", [
        "Ankaŭ en la kazo, ke", "Nur se", "Ĉar", "Antaŭ ol"]),
    ("fi", "Kie la laboro permesas tion, la firmaoj ___ dum unu jaro. (prov-)", "provu", "u-modo: konsilo aŭ alvoko"),
    ("fi", "___ sidas ok horojn ĉe la skribotablo, tiu ne estas produktiva dum ĉiuj ok.", "Kiu", "KI-vorto, kiu respondas al „tiu“"),
    ("fi", "Ne ĉiu laboro taŭgas por tio. ___ tio ne estas kialo por ne provi.", "Tamen", "malgraŭ tio; vorto el la teksto"),
    ("fi", "Oni ne povas ___ la saman modelon al ĉiuj. (trud-)", "trudi", "i-formo"),
    ("fi", "Ili malpli ofte malsaniĝas, kaj ___ ili malpli ofte forestas de la laboro.", "tial", "TI-vorto pri kaŭzo"),
])

os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, "80-ciutage.json"), "w", encoding="utf-8") as fh:
    json.dump(items, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
by = {}
for it in items:
    k = it.get("series_parent") or it["slug"]
    by[k] = by.get(k, 0) + 1
for k, v in by.items():
    print(f"  {k}: 1 reading + {v - 1} exercises")
print("80-ciutage.json", len(items))
