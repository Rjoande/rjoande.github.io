# rjoande.github.io — hub delle mod (GitHub Pages), banner e firma del forum

Repo `Rjoande/rjoande.github.io`, clone in `E:\Giochi\KSP\Mods\_mods-hub\`.
Lo gestisce **000_MASTER**, lavorando direttamente qui (decisione
dell'utente del 2026-12-20; prima stava in `000_MASTER\tools\mods-hub\`
con una copia robocopy). Commit e push restano dell'utente.

Struttura:

- `docs/` — **il sito pubblicato** (GitHub Pages: `main`, cartella
  `/docs`): `index.html`, `.nojekyll`, `covers/`, `banners/`, `hero.jpg`, `og.jpg`. Si genera,
  non si modifica a mano;
- radice — strumenti e dati: `build.py`, `make_covers.py`,
  `make_banners.py`, `make_hero.py`, `make_forum_blocks.py`, `template.html`, `mods.json`,
  `covers.json`, `banners.json`, `you-may-also-like.json`, `art/`;
- solo locali (`.gitignore`): `sources/` (copie delle sorgenti delle
  copertine, ~84 MB), `prove/`, `forum-blocks.html`.

Un solo file di dati, `mods.json`, da cui escono:

- `docs/` — il sito statico per `https://rjoande.github.io/`;
- `signature.txt` — la firma del forum, raggruppata per famiglie, con il
  link "» All my mods" all'hub.

Nato il 2026-12-20 (worklog di MASTER, voci 66–69). Testi della pagina in
inglese; questo README in italiano.

## Comandi

```
python E:\Giochi\KSP\Mods\_mods-hub\build.py
python E:\Giochi\KSP\Mods\_mods-hub\build.py --offline
```

Senza `--offline` lo script legge con `gh` la release più recente di ogni
repo, **pre-release comprese** (tag, data, beta se è pre-release o se il nome
contiene "beta"; il link Download punta a quella release) e lo stato
CKAN (identifier presente in `KSP-CKAN/CKAN-meta` → badge **CKAN**; assente →
**CKAN soon**; lista vuota → nessun badge). Nella pagina pubblicata le
versioni si aggiornano anche da sole: il browser rilegge le release dalle API
di GitHub (cache di 6 ore); se non ci riesce restano i valori della build.
Anche lo stato CKAN si aggiorna da solo, ma solo in un verso: il browser
ricontrolla su CKAN-meta (API di GitHub, cache di 6 ore) le sole mod con
**CKAN soon**, e quando tutti i loro identifier ci sono mostra **CKAN**,
aggiorna il numero di *On CKAN only* e il filtro. Una mod tolta da CKAN
resta **CKAN** fino alla build successiva (scelta del
2026-12-23, per non consumare il limite di 60 richieste l'ora delle API).
Nella pagina, oltre ai filtri per famiglia, l'interruttore **On CKAN only**
mostra solo le mod con badge CKAN (si combina con la famiglia; il numero è
quello della build).
A destra, l'interruttore **Details** (acceso di base dal 2026-12-27, scelta
dell'utente; ricordato tra le visite) mostra in ogni
scheda le etichette di contenuto e la dimensione del download. Le etichette
hanno un ordine fisso d'importanza (Plugin, Config, Models, Textures, Scripts,
Audio, KSPedia): la build le ricava da cosa c'è in `GameData/` del repo al tag
della release, non da quanto pesa (`.dll`, `.cfg` fuori da `Localization/`,
`.mu`, `.dds/.tga/.mbm/.jpg`, `.lua/.ks`, `.wav/.ogg`, `.ksp`; PNG, `.version`
e testi non contano). La dimensione è quella degli zip della release (più zip:
separati da " / "), riletta anche dal browser. La build stampa per ogni mod le
etichette usate e segnala le mod senza `GameData` nel repo (decisione
dell'utente del 2026-12-21).
Nello stesso blocco c'è lo **stato di sviluppo** (standard §4.3): una barra
con le voci fatte (`CHANGELOG.md`: sezioni `## vX.Y.Z` e `[Unreleased]`,
tranne `### Fixed`) contro quelle previste (`ROADMAP.md`: `## Next`,
tratteggiate, e `## Later`), più un'etichetta: *Active development* se Next
ha voci, *More planned* se ne ha solo Later, *Feature-complete* se non c'è
nulla (`- Nothing planned.` non conta). I due file si leggono dal branch
`dev`, dove la roadmap vive, e dal branch principale se `dev` non c'è; una
mod senza `ROADMAP.md` non mostra la barra. Lo stato si aggiorna anche da
solo: il browser rilegge i due file da `raw.githubusercontent.com` (fuori
dal limite delle API; GitHub limita anche questo indirizzo dal 2025-05-08,
senza dire la soglia; cache di 1 ora) e rifà il conteggio con le stesse
regole. Le regole sono scritte due volte, `count_items`/`dev_state` in
`build.py` e `countItems`/`devState` in `template.html`: si cambiano insieme.
Il blocco c'è sempre nella pagina, nascosto se alla build mancava la roadmap.
Le etichette *Active development* e *More planned* aprono la **roadmap in una
finestra** della pagina (decisione dell'utente del 2026-12-27), con il testo già
letto per i conteggi: nessuna richiesta in più. L'etichetta è un link vero a
`ROADMAP.md` su GitHub (branch principale), usato senza JavaScript o con
Ctrl+clic; *Feature-complete* non è un link. Dalla roadmap il link **Changelog**
passa al changelog **nella stessa finestra**, e da lì **Roadmap** riporta
indietro (decisione dell'utente del 2026-12-29); *View on GitHub* apre su
GitHub il file che si sta leggendo. Il changelog è quello di `dev`, quindi
può cominciare con *Unreleased*. La finestra capisce `##`, `###`, paragrafi,
elenchi annidati, `codice`, grassetto, corsivo e link `https`; il resto del
Markdown (tabelle, immagini, HTML) comparirebbe come testo grezzo. Nessun link "Roadmap" nella riga in fondo
alla scheda: è già piena.
Restano legati alla build solo le etichette di contenuto, che cambiano con
una release, e le mod tolte da CKAN.

## `mods.json`

- `groups`: le famiglie, nell'ordine della pagina e della firma; `label`
  per la pagina, `sig` per la firma.
- `mods`: una voce per mod, nell'ordine dentro la famiglia.
  - `id`: nome del file della copertina (`docs/covers/<id>.jpg|png|webp`);
  - `name` per la pagina, `sig` per la firma (oggi le etichette della firma
    dell'utente del 2026-12-20);
  - `thread`, `repo`, `ckan` (lista di identifier: `[]` se non va su CKAN);
    `thread: null` per una mod senza thread proprio (StockNames): il link
    principale e la firma puntano al repo, niente link "Forum thread";
  - `license`: quella dell'ultima release pubblicata (standard §4.6); `null` se non è chiara;
  - `banner_fallback`: URL imgur del banner usato nei primi post (rilevato
    sul forum il 2026-12-20), usato finché manca la copertina; `null` per
    Station Decommission, che non ha un banner;
  - `cover_focus` (facoltativo): `object-position` CSS della copertina,
    per esempio `"50% 30%"`, se il taglio 2:1 sposta il soggetto;
  - `blurb`: una frase in inglese, dalle descrizioni dei repo e dei `.netkan`.
  - `content` (facoltativo): lista di etichette che sostituisce quelle
    calcolate, nell'ordine voluto (oggi KSO, KSPedia, NASA Countdown).
- `previews`: le anteprime della sezione *On the drawing board*, in fondo
  alla pagina (decisione dell'utente del 2026-12-21). Lista **curata a
  mano**: la build non legge `Ideas.md`. Ci vanno solo mod nuove; il futuro
  di una mod esistente sta nel suo `ROADMAP.md`. Restano fuori le idee per uso
  personale, i progetti privati e i lavori su mod di altri autori
  (TweakScale, Hangar Extender). Campi: `id`, `name` (titolo provvisorio),
  `stage` (`idea`, `research`, `design`, `development`, come le fasi
  dell'incubatrice), `blurb` in inglese, `related` (id di mod in `mods`,
  facoltativo), `link` (facoltativo, per esempio una discussione sul forum).
  Una mod pubblica senza ancora una release (oggi Fishbowl) sta qui con
  `stage: development` e `link` al repo; alla prima release passa in `mods`.
  La sezione compare solo con il filtro *All* e senza *On CKAN only*, e non
  entra nei conteggi.

Una mod nuova: una voce in `mods.json`, la sua copertina (`covers.json`,
`make_covers.py`), il banner (`banners.json`, `make_banners.py`),
`build.py`; poi commit e push (utente) e firma da `signature.txt`.

## Copertine e banner

Due immagini diverse per mod (decisione dell'utente del 2026-12-20):

- **banner del forum** (200x100, con il nome): restano nei primi post,
  dove sono l'unica cosa che identifica la mod;
- **copertina dell'hub** (`docs/covers/<id>.jpg`, 800x400, 2:1, **senza
  testo**): la scheda ha già nome e descrizione, quindi la copertina mostra
  la mod (screenshot, interfaccia, mascotte). Soggetto al centro.

Senza copertina la pagina usa il banner del forum; senza nessuno dei due,
il nome. La build elenca le copertine mancanti.

Le sorgenti delle copertine sono **copie dell'hub** in `sources/`: l'hub
non dipende dalle cartelle delle mod, che possono spostare o cancellare i
loro file. `covers.json` dice per ogni mod il file in `sources/`, da dove
è stato copiato (`origin`, percorso sotto `Mods\`), il centro del taglio
2:1 (`center`, 0..1: `[0.5, 0.0]` = allineato in alto) e `pixel` per la
pixel art.
`overlays` (facoltativo) mette sopra la copertina uno o più screenshot
dell'interfaccia, anche loro copiati in `sources/`: `box` = `[x, y,
larghezza]` in frazioni della copertina, con angoli arrotondati, bordo
sottile e ombra (esempio: KRILL, finestra della mod sopra l'illustrazione).

```
python E:\Giochi\KSP\Mods\_mods-hub\make_covers.py
python E:\Giochi\KSP\Mods\_mods-hub\make_covers.py krab elk
python E:\Giochi\KSP\Mods\_mods-hub\make_covers.py --import
```

`--import` copia in `sources/` le `origin` che mancano (mai sovrascrive):
per cambiare un'immagine si toglie la vecchia copia, si aggiorna
`covers.json` e si rilancia. Le copertine in `docs/covers/` si rifanno
sempre da `sources/`, mai a mano. `provino.jpg` (candidate del
2026-12-20) e `copertine-prova.jpg` (le copertine attuali affiancate)
servono solo a scegliere.

`make_covers.py` sa anche ritagliare la sorgente (`crop`), ripulirla
(`clean`: rettangoli riempiti e linee cancellate interpolando i pixel ai
lati) e ritagliare le sovrapposizioni: formato completo nel docstring.

**Prove** (`prove/`): stesso formato in `prove/covers-prove.json`,
uscita in `prove/`, il sito non le vede:

```
python make_covers.py --config prove/covers-prove.json --out prove
```

Una prova approvata passa in `covers.json` (stessa voce) e si rifà con
`make_covers.py`. `prove/prove-affiancate.jpg` le mostra insieme.

Al 2026-12-20 tutte e 16 le mod hanno la copertina. Artwork dell'utente
in `art/` (`NCD.jpeg`, `RB.jpeg`). StockNames: diff in stile GitHub del
rinomino `JNSQKerbin` → `Kerbin` (righe vere di `JNSQ-Reborn/Bodies/Kerbin.cfg`),
generato da `art/make_stocknames_diff.py` in `art/StockNames-diff.png`.
KSO e Time for Science: screenshot dell'install reale scelti dall'utente il
2026-12-23 (KSO: nave con anello centrifugo in controluce, screenshot12;
T4S: rover su terreno rossastro, screenshot21), con sopra la finestra della
mod (risultati per KSO, finestra di T4S). Gli altri scatti della serie
restano in `000_Testbed\risposte\_liberi\MASTER\20261223-install-reale\`.

**Repertorio** (`sources/repertorio/`, solo locale): scatti dell'utente
senza una destinazione, catalogati in `indice.md`. Guardare lì prima di
chiedere screenshot nuovi.

## Testata e anteprima dei link

`make_hero.py` ricava da uno screenshot dell'install reale (copia in
`sources/hero-shuttle-dawn.png`; origine e tagli nel dizionario `HERO`
dello script):

- `docs/hero.jpg` (2400x600, senza testo): sfondo della testata; titolo e
  sottotitolo sono HTML, sopra due sfumature del template (scura a sinistra,
  verso il fondo pagina in basso); su mobile l'immagine si sposta a destra;
- `docs/og.jpg` (1200x630, con titolo): anteprima dei link condivisi
  (`og:image`, `twitter:card`).

Scelta dell'utente del 2026-12-21: alba vista dalla cabina dello shuttle
(screenshot1 del 2026-12-21). Per cambiarla: nuova copia in `sources/`,
`HERO` aggiornato, `make_hero.py`, poi `build.py`.

## Banner del forum

I banner delle sezioni "You may also like..." dei primi post (200x100)
sono serviti dall'hub, `https://rjoande.github.io/banners/<id>.png`
(decisione dell'utente del 2026-12-20): il forum incorpora le immagini
dall'URL originale, senza copia (verificato quel giorno), quindi
sostituire un file aggiorna tutti i thread (cache di GitHub Pages: 10
minuti). **Id e percorsi non si cambiano più**: ogni thread li cita.

`make_banners.py` li ricava dalle copertine (`docs/covers/<id>.jpg`):
sfumatura nera in basso, titolo bianco, sottotitolo arancione facoltativo,
angoli retti; testi in `banners.json`. Rifarli dopo aver cambiato una
copertina:

```
python E:\Giochi\KSP\Mods\_mods-hub\make_banners.py
python E:\Giochi\KSP\Mods\_mods-hub\make_banners.py krab elk
```

Abbinamenti per thread in `you-may-also-like.json` (`now` = forum, `new` =
proposta); `make_forum_blocks.py` scrive `forum-blocks.html` (locale, non
pubblicato): un blocco per thread con la struttura del forum (H4, paragrafo
centrato di banner cliccabili, link all'hub) e il pulsante **Copia**, che
copia il blocco come testo formattato.

I vecchi banner imgur (`banner_fallback` in `mods.json`) restano solo come
riserva della pagina.

## Testate dei thread e dei README

`docs/headers/<id>.jpg`, 1200x300, servite da
`https://rjoande.github.io/headers/<id>.jpg` (approvate dall'utente il
2026-12-23): aprono il primo post dei thread e il `README.md` delle mod. Titolo
a sinistra su fondo scuro, sorgente della copertina che sfuma a destra. Tagli in
`headers.json`, testi gli stessi dei banner (`banners.json`). Come per i banner,
**id e percorsi non si cambiano più**. Rifarle dopo aver cambiato la sorgente di
una copertina:

```
python E:\Giochi\KSP\Mods\_mods-hub\make_headers.py
python E:\Giochi\KSP\Mods\_mods-hub\make_headers.py krab elk
```

Situational Awareness fa eccezione (scelta dell'utente del 2026-12-23): sorgente
propria (razzo sopra le nuvole, `sources/sa-above-clouds.png`) e pannello della
mod in vista, perché il pannello è la mod. Lo stesso giorno, su richiesta
dell'utente, copertina e banner di SA sono passati alla stessa sorgente (prima:
il C-130 all'alba), con il pannello in alto a destra come nella testata. Alternative scartate in
`prove/headers-sa.json`.
Criteri: `000_MASTER\notes\immagini-forum.md`.

Una mod senza copertina né banner (un'anteprima, come Fishbowl) mette in
`headers.json` anche `source` (con `origin`), `title` e `sub`. Fishbowl
(2026-12-23, richiesta della sua sessione, sottotitolo scelto dall'utente):
scatto provvisorio dell'RF-16 Falco (`sources/fishbowl-falco.png`), da
sostituire alla prima release con materiale fatto apposta, stesso URL.

## Pubblicazione (utente)

Ogni aggiornamento: MASTER rigenera `docs/` con gli script, poi l'utente
fa commit e push su `main`. Pages serve `main` / `docs` (Settings → Pages
→ Deploy from a branch); gli indirizzi pubblici non dipendono dalla
cartella (`/covers/…`, `/banners/…`).

**Convivenza con le Pages di progetto** (verificato il 2026-12-20 con le
API di GitHub): l'unico altro repo con Pages è RealBattery, pagina di
progetto su `https://rjoande.github.io/RealBattery/` (ramo `gh-pages`,
nessun dominio personalizzato). Il sito utente occupa la radice e le
pagine di progetto restano sui loro percorsi. Regole:

- in `docs/` non creare mai una cartella con il nome di un repo che ha
  Pages (oggi `RealBattery/`), perché si sovrapporrebbe al percorso
  della pagina di progetto;
- non dare al sito utente un dominio personalizzato (`CNAME`) senza
  pensarci: le pagine di progetto lo seguirebbero e cambierebbero
  indirizzo.
