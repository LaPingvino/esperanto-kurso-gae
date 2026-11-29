"""python content/builder/frazaro.py content/builder

Writes 95-frazaro.json: the phrasebook (docs/GAPS.md, gap 5), A1-A2.
Self-written, no copied text. One short dialogue per situation (series
"frazaro", readings), each with its own series of phrasebook items under it
(series_parent): a situation, told in simple Esperanto, and the phrases to
choose from (type phrasebook with options: model.IsChoice, judged by
correct_index like a multiple choice). No item asks in English: the
situation is the question. Starting levels are honest guesses at the middle
of A1 or A2; Glicko settles them."""
import hashlib, json, os, sys

OUT = sys.argv[1]
SELF = "esperanto-kurso.net (konstruanto)"
MID = {"A1": 1100, "A2": 1300}
SERIES, LABEL = "frazaro", "Frazaro: ĉiutagaj frazoj (A1–A2)"


def place(slug, opts):
    """Correct option first in the source; put it at a fixed, slug-derived index."""
    k = int(hashlib.sha256(slug.encode()).hexdigest(), 16) % len(opts)
    o = opts[1:]
    o.insert(k, opts[0])
    return o, k


items = []
order = 0


def situation(slug, level, title, text, tags, label, phrases):
    """A dialogue and, under it, its phrasebook items (series SLUG-ekz).
    Each phrase is (situation, right phrase, wrong phrases...)."""
    global order
    order += 1
    items.append({"slug": slug, "type": "reading", "rating": MID[level] - 50,
                  "content": {"title": title, "text": text.strip()},
                  "tags": ["legado", "frazaro", "dialogo"] + tags, "source": SELF,
                  "series_slug": SERIES, "series_order": order, "series_label": LABEL})
    series = slug + "-ekz"
    for n, (q, *opts) in enumerate(phrases, 1):
        es = f"{series}-{n:02d}"
        assert 3 <= len(opts) <= 5 and len({o.strip().lower() for o in opts}) == len(opts), es
        assert "?" in q or q.endswith("."), es
        o, k = place(es, list(opts))
        items.append({"slug": es, "type": "phrasebook", "rating": MID[level] - 40 + (n % 5) * 20,
                      "content": {"question": q, "options": o, "correct_index": k, "answer": opts[0]},
                      "tags": ["frazaro", "elekti"] + tags, "source": SELF,
                      "series_slug": series, "series_order": n,
                      "series_label": "Frazoj: " + label, "series_parent": slug})


# ---------------------------------------------------------------- greetings
situation("frazaro-salutoj", "A1", "Saluti kaj konatiĝi", """
— Saluton! Mi estas Ana. Kiel vi nomiĝas?
— Saluton, Ana! Mi nomiĝas Petro.
— Kiel vi fartas, Petro?
— Bone, dankon. Kaj vi?
— Ankaŭ bone. De kie vi venas?
— Mi venas el Brazilo. Kaj vi?
— Mi venas el Pollando. Mi ĝojas konatiĝi kun vi!
— Ankaŭ mi! Ĝis revido!
— Ĝis!

Matene oni diras: „Bonan matenon!“ Tage: „Bonan tagon!“ Vespere: „Bonan vesperon!“ Kaj antaŭ la dormo: „Bonan nokton!“ Al gasto oni diras: „Bonvenon!“
""", ["salutoj"], "Saluti kaj konatiĝi", [
    ("Estas la oka matene. Vi renkontas vian najbaron. Kion vi diras?",
     "Bonan matenon!", "Bonan nokton!", "Ĝis revido!", "Bonan apetiton!"),
    ("Estas malfrue, kaj via infano iras en la liton. Kion vi diras?",
     "Bonan nokton!", "Bonan matenon!", "Saluton!", "Bonvenon!"),
    ("Vi volas scii la nomon de nova amiko. Kion vi demandas?",
     "Kiel vi nomiĝas?", "Kiel vi fartas?", "Kiom ĝi kostas?", "Kioma horo estas?"),
    ("Iu demandas vin: „Kiel vi fartas?“ Vi fartas bone. Kion vi respondas?",
     "Bone, dankon. Kaj vi?", "Mi nomiĝas Petro.", "Mi venas el Brazilo.", "Ne dankinde."),
    ("Vi foriras de amiko. Kion vi diras?",
     "Ĝis revido!", "Bonan matenon!", "Bonvenon!", "Kiel vi nomiĝas?"),
    ("Vi volas scii, el kiu lando venas nova konato. Kion vi demandas?",
     "De kie vi venas?", "Kien vi iras?", "Kiam vi venos?", "Kiel vi fartas?"),
    ("Gasto venas en vian hejmon la unuan fojon. Kion vi diras?",
     "Bonvenon!", "Ĝis revido!", "Bonan nokton!", "Pardonu!"),
    ("Vi ĵus konatiĝis kun nova homo, kaj vi estas kontenta. Kion vi diras?",
     "Mi ĝojas konatiĝi kun vi!", "Mi bedaŭras.", "Mi ne komprenas.", "Ne dankinde."),
])

# ---------------------------------------------------------------- polite words
situation("frazaro-gxentilaj-vortoj", "A1", "Ĝentilaj vortoj", """
Ĝentilaj vortoj helpas ĉiutage.

Kiam oni petas ion, oni diras „bonvolu“: „Bonvolu doni al mi la salon.“

Kiam oni ricevas ion, oni diras „dankon“: „Dankon!“ aŭ „Koran dankon!“ La alia respondas: „Ne dankinde.“

Kiam oni faris eraron, oni diras „pardonu“: „Pardonu, mi ne intencis tion.“ La alia respondas: „Ne gravas.“

Kiam oni ne komprenas, oni diras: „Mi ne komprenas. Bonvolu ripeti.“ aŭ „Bonvolu paroli pli malrapide.“

Kiam iu komencas manĝi, oni diras: „Bonan apetiton!“ Kaj kiam iu havas naskiĝtagon: „Feliĉan naskiĝtagon!“
""", ["ĝentileco"], "Ĝentilaj vortoj", [
    ("Vi volas, ke iu donu al vi la salon. Kion vi diras?",
     "Bonvolu doni al mi la salon.", "Dankon pro la salo.", "Ne dankinde.", "Bonan apetiton!"),
    ("Amiko donas al vi donacon. Kion vi diras?",
     "Koran dankon!", "Ne dankinde.", "Pardonu!", "Bonan nokton!"),
    ("Iu diras al vi: „Dankon!“ Kion vi respondas?",
     "Ne dankinde.", "Bonan nokton!", "Pardonu!", "Mi ne komprenas."),
    ("En la buso vi hazarde puŝis homon. Kion vi diras?",
     "Pardonu!", "Dankon!", "Bonvenon!", "Bonan apetiton!"),
    ("Iu parolas tro rapide, kaj vi ne komprenas. Kion vi diras?",
     "Bonvolu paroli pli malrapide.", "Bonvolu paroli pli rapide.", "Dankon, mi komprenas.", "Ne gravas."),
    ("Via amiko komencas manĝi. Kion vi diras?",
     "Bonan apetiton!", "Feliĉan naskiĝtagon!", "Bonan vojaĝon!", "Pardonu!"),
    ("Iu pardonpetas al vi, sed la afero estas malgranda. Kion vi respondas?",
     "Ne gravas.", "Ne dankinde.", "Bonvenon!", "Bonan apetiton!"),
    ("Hodiaŭ via fratino havas naskiĝtagon. Kion vi diras al ŝi?",
     "Feliĉan naskiĝtagon!", "Bonan apetiton!", "Ne gravas.", "Ĝis revido!"),
    ("Vi ne aŭdis, kion la instruisto diris. Kion vi diras?",
     "Bonvolu ripeti.", "Dankon, mi aŭdis.", "Ne dankinde.", "Bonan tagon!"),
])

# ---------------------------------------------------------------- shop
situation("frazaro-vendejo", "A1", "En la vendejo", """
— Bonan tagon! Kion vi deziras?
— Bonan tagon! Kilogramon da pomoj, mi petas.
— Jen. Ĉu ankoraŭ ion?
— Jes, du panojn. Kiom kostas ĉio?
— Kvin eŭrojn, mi petas.
— Ĉu mi povas pagi per karto?
— Kompreneble.
— Ĉu vi havas sakon por mi?
— Jes, jen.
— Dankon. Ĝis revido!
— Ĝis revido!
""", ["aĉetado"], "En la vendejo", [
    ("Vi volas scii la prezon. Kion vi demandas?",
     "Kiom kostas tio?", "Kioma horo estas?", "Kie estas la stacidomo?", "Kiel vi fartas?"),
    ("La vendisto demandas: „Kion vi deziras?“ Vi volas pomojn. Kion vi respondas?",
     "Kilogramon da pomoj, mi petas.", "Mi ne ŝatas pomojn.", "Mi jam havas pomojn.", "Pomoj estas ruĝaj."),
    ("Vi ne havas monon en la poŝo, nur bankkarton. Kion vi demandas?",
     "Ĉu mi povas pagi per karto?", "Ĉu vi havas sakon?", "Kiom kostas la karto?", "Kie estas la necesejo?"),
    ("Vi bezonas sakon por viaj aĉetoj. Kion vi demandas?",
     "Ĉu vi havas sakon por mi?", "Ĉu vi havas tempon por mi?", "Ĉu vi parolas Esperanton?", "Ĉu tio estas via sako?"),
    ("La vendisto demandas: „Ĉu ankoraŭ ion?“ Vi volas nenion plu. Kion vi respondas?",
     "Ne, dankon. Tio estas ĉio.", "Jes, du panojn.", "Bonan apetiton!", "Mi ne komprenas."),
    ("La ĉemizo estas tro granda por vi. Kion vi demandas?",
     "Ĉu vi havas pli malgrandan?", "Ĉu vi havas pli grandan?", "Ĉu ĝi estas blua?", "Kiom kostas la pano?"),
    ("La prezo estas tro alta por vi. Kion vi diras?",
     "Tio estas tro multekosta.", "Tio estas tre malmultekosta.", "Mi prenos du.", "Bonvolu doni pli."),
    ("Vi serĉas lakton, sed ne trovas ĝin. Kion vi demandas?",
     "Kie estas la lakto?", "Kiom kostas la pomoj?", "Kiu trinkis la lakton?", "Ĉu vi ŝatas lakton?"),
])

# ---------------------------------------------------------------- café
situation("frazaro-kafejo", "A1", "En la kafejo", """
— Bonan vesperon! Ĉu ĉi tiu tablo estas libera?
— Jes, bonvolu sidiĝi. Jen la menuo.
— Dankon. Kafon kun lakto, mi petas.
— Kaj por vi, sinjorino?
— Teon sen sukero, mi petas. Kaj ĉu vi havas ion sen viando?
— Jes, ni havas bonan legoman supon.
— Bone, unu supon, mi petas.

Poste:
— La kalkulon, mi petas.
— Jen. Entute dek du eŭroj.
— Jen dek kvin. La resto estas por vi.
— Koran dankon!
""", ["kafejo", "manĝaĵoj"], "En la kafejo", [
    ("Vi eniras kafejon kaj vidas malplenan tablon. Kion vi demandas la kelneron?",
     "Ĉu ĉi tiu tablo estas libera?", "Kie mi povas aĉeti bileton?", "Kiom kostas la tablo?", "Ĉu vi havas sakon?"),
    ("Vi volas trinki kafon kun lakto. Kion vi diras al la kelnero?",
     "Kafon kun lakto, mi petas.", "Kafon sen lakto, mi petas.", "Mi ne trinkas kafon.", "La kalkulon, mi petas."),
    ("Vi finis manĝi kaj volas pagi. Kion vi diras?",
     "La kalkulon, mi petas.", "La menuon, mi petas.", "Bonan apetiton!", "Ankoraŭ unu kafon, mi petas."),
    ("Vi volas vidi, kion oni povas manĝi kaj trinki. Kion vi petas?",
     "La menuon, mi petas.", "La kalkulon, mi petas.", "Sakon, mi petas.", "Bileton, mi petas."),
    ("Vi ne manĝas viandon. Kion vi demandas?",
     "Ĉu vi havas ion sen viando?", "Ĉu vi havas ion kun viando?", "Kiom kostas la viando?", "Kiu manĝis la viandon?"),
    ("Vi volas lasi al la kelnero la reston de la mono. Kion vi diras?",
     "La resto estas por vi.", "Mi ne havas monon.", "Kie estas la resto?", "Bonvolu redoni la reston."),
    ("Vi bezonas la necesejon. Kion vi demandas?",
     "Kie estas la necesejo?", "Kiom kostas la necesejo?", "Ĉu la necesejo estas bona?", "Kiam la kafejo fermiĝas?"),
    ("La kelnero demandas: „Ĉu vi volas ion por manĝi?“ Vi volas supon. Kion vi respondas?",
     "Jes, unu supon, mi petas.", "Ne, mi ne malsatas.", "Jes, la kalkulon, mi petas.", "Mi jam pagis."),
])

# ---------------------------------------------------------------- directions
situation("frazaro-vojo", "A2", "Demandi la vojon", """
— Pardonu, ĉu vi povas helpi min? Mi serĉas la stacidomon.
— Jes, kompreneble. Iru rekte ĝis la dua strato, kaj tie turniĝu maldekstren.
— Ĉu ĝi estas malproksime?
— Ne, nur dek minutojn piede. La stacidomo estas apud la granda parko, kontraŭ la poŝtejo.
— Ĉu mi povas iri tien ankaŭ per buso?
— Jes, la buso numero kvar haltas tie. La bushaltejo estas ĉe la angulo, dekstre.
— Kie mi povas aĉeti bileton?
— En la buso mem, ĉe la ŝoforo.
— Koran dankon!
— Ne dankinde. Bonan vojaĝon!
""", ["vojo", "urbo"], "Demandi la vojon", [
    ("Vi ne scias, kie estas la stacidomo. Kion vi demandas preterpasanton?",
     "Pardonu, kie estas la stacidomo?", "Pardonu, kiam estas la stacidomo?", "Kiom kostas la stacidomo?", "Ĉu la stacidomo estas bela?"),
    ("Iu diras al vi: „Turniĝu maldekstren.“ Kien vi iras?",
     "Al la maldekstra flanko.", "Al la dekstra flanko.", "Rekte antaŭen.", "Reen."),
    ("Vi volas scii, ĉu vi povas piediri tien. Kion vi demandas?",
     "Ĉu ĝi estas malproksime?", "Ĉu ĝi estas nova?", "Ĉu ĝi estas via?", "Ĉu ĝi estas multekosta?"),
    ("Iu diras al vi: „Iru rekte ĝis la dua strato.“ Kion vi faras?",
     "Mi iras antaŭen ĝis la dua strato.", "Mi tuj turniĝas dekstren.", "Mi iras reen al la unua strato.", "Mi atendas la duan buson."),
    ("Vi perdiĝis en nekonata urbo. Kion vi diras al preterpasanto?",
     "Pardonu, mi perdiĝis. Ĉu vi povas helpi min?", "Pardonu, ĉu vi perdiĝis?", "Mi konas la urbon tre bone.", "Bonvenon en nia urbo!"),
    ("Vi volas scii, kiu buso iras al la urbocentro. Kion vi demandas?",
     "Kiu buso iras al la centro?", "Kiom da busoj estas en la urbo?", "Kiu aĉetis la buson?", "Ĉu vi ŝatas busojn?"),
    ("Turisto demandas vin pri la vojo, sed vi ne konas la urbon. Kion vi respondas?",
     "Pardonu, ankaŭ mi ne konas la urbon.", "Jes, iru rekte kaj poste dekstren.", "Ne dankinde.", "Bonan apetiton!"),
    ("„La stacidomo estas kontraŭ la poŝtejo.“ Kie estas la poŝtejo?",
     "Ĉe la alia flanko de la strato, kontraŭ la stacidomo.", "En la stacidomo.", "Malantaŭ la parko, malproksime.", "Sur la tegmento de la stacidomo."),
])

# ---------------------------------------------------------------- train
situation("frazaro-trajno", "A2", "Bileto kaj trajno", """
— Bonan matenon. Unu bileton al Krakovo, mi petas.
— Ĉu nur tien, aŭ tien kaj reen?
— Tien kaj reen, mi petas. Kiam foriras la sekva trajno?
— Je la deka kaj duono, de la kajo tri.
— Ĉu mi devas ŝanĝi trajnon survoje?
— Ne, la trajno iras rekte. La vojaĝo daŭras du horojn.
— Kiom kostas la bileto?
— Tridek eŭrojn.
— Jen. Dankon!

Sur la kajo:
— Pardonu, ĉu ĉi tiu trajno iras al Krakovo?
— Jes. Rapidu, ĝi baldaŭ foriros!
""", ["vojaĝado", "trajno"], "Bileto kaj trajno", [
    ("Vi volas veturi al Krakovo kaj poste reveni hejmen. Kion vi diras ĉe la giĉeto?",
     "Bileton tien kaj reen al Krakovo, mi petas.", "Bileton nur tien al Krakovo, mi petas.", "Mi ĵus revenis el Krakovo.", "Kie estas Krakovo?"),
    ("Vi volas scii, kiam foriros la sekva trajno. Kion vi demandas?",
     "Kiam foriras la sekva trajno?", "Kiam foriris la lasta trajno?", "Kiom kostas la trajno?", "Kiu veturigas la trajnon?"),
    ("Vi ne scias, ĉu vi devas ŝanĝi trajnon survoje. Kion vi demandas?",
     "Ĉu mi devas ŝanĝi trajnon?", "Ĉu mi devas aĉeti trajnon?", "Ĉu vi ŝatas trajnojn?", "Ĉu la trajno estas plena?"),
    ("Sur la kajo vi volas esti certa, ke la trajno iras al Krakovo. Kion vi demandas?",
     "Pardonu, ĉu ĉi tiu trajno iras al Krakovo?", "Pardonu, ĉu vi estas el Krakovo?", "Pardonu, ĉu vi havas bileton?", "Pardonu, kioma horo estas?"),
    ("La oficisto diras: „Je la deka kaj duono.“ Kiam foriras la trajno?",
     "Je 10:30", "Je 10:15", "Je 9:30", "Je 12:00"),
    ("En la trajno iu sidas sur via loko. Kion vi diras ĝentile?",
     "Pardonu, mi kredas, ke tio estas mia loko.", "Bonvolu sidiĝi sur mian lokon.", "Dankon pro la loko.", "Ĉu vi volas mian bileton?"),
    ("La trajno malfruas. Vi volas scii, kiom longe vi devos atendi. Kion vi demandas?",
     "Kiom da minutoj la trajno malfruas?", "Kial la trajno estas tiel rapida?", "Kiom kostas la malfruo?", "Ĉu la trajno jam foriris?"),
])

# ---------------------------------------------------------------- help
situation("frazaro-helpo", "A2", "Helpon!", """
Kiam vi bezonas helpon, ne timu peti ĝin.

— Helpon! Mia amiko falis, kaj li ne povas stari!
— Kio okazis? Ĉu li sangas?
— Ne, sed lia kruro tre doloras.
— Mi tuj vokos ambulancon. Restu kun li.

Poste, ĉe la kuracisto:
— Kio doloras al vi?
— Mia kapo doloras, kaj mi havas febron.
— Ekde kiam?
— Ekde hieraŭ.

Aliaj utilaj frazoj: „Voku la policon!“, „Kie estas la plej proksima apoteko?“, „Mi perdis mian pasporton.“, „Fajro! Ĉiuj eliru!“ En la tuta Eŭropa Unio kaj en multaj aliaj landoj la telefona numero por urĝa helpo estas 112.
""", ["helpo", "sano"], "Helpon!", [
    ("Homo falis sur la strato kaj ne moviĝas. Kion vi krias?",
     "Helpon! Voku ambulancon!", "Voku taksion!", "Ne gravas!", "Bonan vojaĝon!"),
    ("Iu ŝtelis vian monujon. Kion vi diras?",
     "Voku la policon!", "Voku la kuraciston!", "Voku la kelneron!", "Voku la instruiston!"),
    ("La kuracisto demandas: „Kio doloras al vi?“ Via kapo doloras. Kion vi respondas?",
     "Mia kapo doloras.", "Mia piedo doloras.", "Mia kapo fartas bone.", "Mi ne havas kapon."),
    ("Vi perdis vian pasporton. Kion vi diras ĉe la polico?",
     "Mi perdis mian pasporton.", "Mi trovis vian pasporton.", "Jen mia pasporto.", "Mi ne bezonas pasporton."),
    ("Vi bezonas medikamenton. Kion vi demandas?",
     "Kie estas la plej proksima apoteko?", "Kie estas la plej proksima kafejo?", "Kiam fermiĝas la lernejo?", "Kiom kostas la hotelo?"),
    ("Vi vidas fajron en la domo. Kion vi krias?",
     "Fajro! Ĉiuj eliru!", "Fajro! Ĉiuj eniru!", "Bonan nokton!", "Ne gravas!"),
    ("Vi fartas malbone kaj devas sidiĝi. Kion vi diras?",
     "Mi fartas malbone. Ĉu mi povas sidiĝi?", "Mi fartas bone, dankon.", "Ĉu vi volas sidiĝi?", "Mi ŝatus kafon."),
    ("Kiun numeron oni vokas en la Eŭropa Unio por urĝa helpo?",
     "112", "321", "1887", "500"),
])

os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, "95-frazaro.json"), "w", encoding="utf-8") as fh:
    json.dump(items, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
by = {}
for it in items:
    k = it.get("series_parent") or it["slug"]
    by[k] = by.get(k, 0) + 1
for k, v in by.items():
    print(f"  {k}: 1 dialogue + {v - 1} phrases")
print("95-frazaro.json", len(items))
