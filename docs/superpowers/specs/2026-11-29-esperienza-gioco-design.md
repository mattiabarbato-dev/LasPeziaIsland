# Progetto: esperienza di gioco, missioni e GUI (2026-11-29)

Isola UEFN "Passeggiata Morin" (La Spezia). Codice Verse in `Fortnite Projects/LasPezia_Island/Content/Progressione/`,
copia in `verse/Progressione/` del repository. Storia, sistemi e regole esistenti: `docs/design_progressione.md`.
Ricerca di partenza: `docs/brainstorming_esperienza.md`.

## 1. Intento

Chi entra nell'isola deve **restare a giocare, esplorare la città e voler arrivare in fondo alla storia**, e deve avere un
motivo per **tornare il giorno dopo**. Tutto deve rispettare le regole Epic per i creatori (Fortnite Creator Rules /
Community Rules, regole di Discover) e la legge.

Il motore principale di Discover è l'ingaggio: tempo di gioco, abbandoni, partite oltre i 5 minuti, ritorno il giorno dopo.

## 2. Obiettivi, non-obiettivi, anti-obiettivi

**Obiettivi**
- Storia in 3 capitoli invariata (Faro → Garibaldi → Verdi). La Regina degli Specchi resta l'ultimo capitolo e si batte
  **solo in squadra**.
- **Sistema di missioni** dato dagli NPC esistenti, con ricompense in PILA, reputazione e **sblocco di armi**.
- **Grande varietà di armi**: le missioni le sbloccano nel negozio di Gianni, poi si **comprano con la PILA** (decisione dell'utente).
- **"Dopo la Regina" senza nuovi quartieri**: evento a orario "Notte delle Ombre" per tutti, con contenuti riservati a chi
  ha battuto la Regina (boss eroici, missioni del capitolo finale, armi più rare).
- Motivi per tornare: **missioni giornaliere**, corsa **Morin Rush** con record, **podio top 10** del server dietro lo spawn.
- **GUI coerente**: uno stile per tutti i pannelli, controller supportato, barra del boss con timer, avvisi a colori.

**Non-obiettivi**
- Nuovi quartieri o asset pesanti (il download è a ~385 MiB su 400 MiB; l'unico limite reale è quello di pubblicazione).
- Classifica globale di tutti i giocatori di sempre (Verse non legge i dati di chi non è in partita né i nomi).
- Acquisti con soldi veri (In-Island Transactions): non previsti.

**Anti-obiettivi (sarebbe un fallimento anche se funziona)**
- Premi in cambio di like, preferiti o follow; casse a sorpresa a pagamento; testi violenti ("uccidere") o non adatti a tutte le età.
- Grind che obbliga a ripetere la stessa cosa a lungo per avanzare nella storia principale.
- Menu che rubano i comandi o si bloccano col controller (problema noto della UI Verse su console).
- Cancellare salvataggi o rendere illeggibili i dati persistenti esistenti.
- Peggiorare la riconoscibilità della città (pilastro 1 di CLAUDE.md): niente oggetti che coprono golfo, ponte e faro.

## 3. Vincoli

- **Regole dell'utente:** tutto si paga in PILA, niente gratis (memoria `utente-tutto-in-pila`); testi conformi a Epic
  ("eliminare", niente premi per like); mai avviare il gioco o la sessione (le prove le fa l'utente); non cancellare attori
  o file senza conferma; lavoro a passi, ognuno salvato e provato dall'utente prima del successivo; commit solo dopo la prova.
- **Dati persistenti** (`progression_data`, classe `<persistable>` final): campi nuovi solo **in fondo** e **con valore
  predefinito**; mai rinominare o togliere campi; aumentare il limite di `MaxCompletedQuests` (64) se servono più missioni.
- **Verse/UEFN:** `GetSecondsSinceEpoch()` disponibile (giorno = Floor(secondi / 86400)); `day_sequence_device` cambia la
  luce per tutti; `post_process_device` per singolo giocatore; `beacon_device` mostrabile per giocatore;
  `player_reference_device` per ologramma e nome; `guard_spawner_device` salute/scudo massimi 10000 ciascuno;
  UI Verse: `button` base per pulsanti su misura (già in `shop_widgets.verse`).
- **Download:** non aggiungere texture o mesh se non indispensabili; armi e device Fortnite non pesano.

## 4. Approcci considerati per il "dopo la Regina"

| Approccio | Pro | Contro | Esito |
|---|---|---|---|
| A. Notte come evento a orario per tutti + contenuti notturni riservati a chi ha battuto la Regina | 0 MiB, crea appuntamenti, vetrina per chi non ha finito | la notte non è un premio esclusivo | **scelto** (con B) |
| B. Armeria da collezionare + missioni giornaliere + podio | motivo per tornare ogni giorno, 0 MiB | da solo non continua la storia | **scelto** (con A) |
| C. Capitolo 2 su un'isola nuova collegata da portale | spazio nuovo | i progressi non passano da un'isola all'altra | scartato per ora |
| Notte solo per un giocatore (filtro post-elaborazione) | esclusiva | sembra un filtro, sole e ombre restano diurni: contro il realismo | scartato |

Armi: le missioni **sbloccano** le armi nel negozio, poi si **comprano** con la PILA (scelta dell'utente, preferita al dono diretto).

## 5. Il sistema, parte per parte

### 5.1 Missioni (`quest_*.verse`)
- **Chi le dà:** gli NPC esistenti (Nonna Pina, Gino, Gianni, Baciccia, Nando, Gegia, Carlin). Parlando con un NPC si apre un
  pannello (stile `shop_widgets`) con le sue missioni: disponibile / attiva / completata / bloccata (con il motivo).
- **Una missione attiva alla volta** per giocatore (scelta mia: tiene chiara la riga OBIETTIVO). La missione attiva si
  mostra nella riga OBIETTIVO al posto del passo della storia; con nessuna missione attiva si torna al passo della storia.
- **Tipi di obiettivo** (contatori): elimina N Ombre in una zona; apri N casse in una zona; raggiungi un punto (anche con un
  mezzo noleggiato); sconfiggi un boss (contribuendo al danno); completa Morin Rush sotto un tempo.
- **Catena:** ogni NPC ha 3-5 missioni in fila; completarne una sblocca la successiva. Le missioni di un capitolo sono
  disponibili solo dopo aver sbloccato quella zona.
- **Ricompensa:** PILA + reputazione + (spesso) sblocco di un'arma nel negozio. Avviso "MISSIONE COMPLETATA!" con l'arma sbloccata.
- **Salvataggio:** le completate vanno in `CompletedQuests` (già esistente, id brevi). Il progresso della missione attiva
  (id + contatore) va in **due campi nuovi** in fondo a `progression_data` (`ActiveQuest:string = ""`, `ActiveQuestProgress:int = 0`).
- Contenuto: circa 25-30 missioni di storia (lista e testi da scrivere nel piano, testi corti e concreti).

### 5.2 Armeria nel negozio di Gianni
- Menu a due colonne esistente esteso a **schede per tipo** (es. PISTOLE, FUCILI A POMPA, D'ASSALTO, PRECISIONE, ESPLOSIVI,
  CURE/MUNIZIONI) con rarità da comune a mitica; circa 20-30 articoli.
- Arma **bloccata**: visibile, grigia, con "Sblocca: <missione/NPC>". Arma **sbloccata**: prezzo in PILA e COMPRA.
- Lo sblocco si **ricava dalle missioni completate** (nessun campo nuovo): tabella articolo → id della missione che lo sblocca.
- Prezzi crescenti per rarità (bilanciamento nel piano, partendo dai prezzi approvati: pistola 50, pompa 100, assalto 150).
- Ogni articolo = un `item_granter_device` (come oggi).

### 5.3 La Regina degli Specchi "solo in squadra"
- Salute e scudo al massimo (10000 + 10000) e **invulnerabile finché gli specchi sono interi**.
- **4 specchi** nella piazza (bersagli colpibili): si rompono solo se colpiti **entro pochi secondi l'uno dall'altro** e da
  **almeno 2 giocatori diversi**; rotti tutti, la Regina diventa vulnerabile per una finestra di tempo, poi gli specchi si
  ricompongono. Così da soli non si può vincere (la regola "2 giocatori diversi" è la garanzia).
- Alla vittoria: premio a chi ha danneggiato quella vita (regola esistente) e **campo nuovo** `ReginaDefeated:logic = false`.
- Avviso a chi entra a Verdi da solo: "La Regina si batte solo in squadra".

### 5.4 Notte delle Ombre (evento per tutti)
- Ogni ~20 minuti (regolabile) un `day_sequence_device` porta la città dal tramonto alla notte per ~5 minuti, poi torna il giorno.
  Annuncio 60 s prima a tutti.
- Durante la notte, per tutti: Ombre più numerose/forti (generatori notturni), ricompense delle guardie doppie.
- Per chi ha `ReginaDefeated`: **boss eroici** notturni (versioni più forti dei tre boss) e **missioni del capitolo finale**
  che sbloccano le armi più rare. Chi non l'ha battuta vede il fascio di luce del boss eroico con "Batti la Regina per sfidarlo"
  e non riceve premi dai boss eroici.

### 5.5 Ritorno
- **Missioni giornaliere:** 3 al giorno, prese da un elenco con un'estrazione che dipende dal giorno (uguale per tutti quel
  giorno), si azzerano alla mezzanotte UTC. Campi nuovi: `DailyDay:int = 0`, `DailyProgress:[]int = array{}` (o equivalente).
  Premio: PILA e reputazione; niente premi legati a like o ad accessi consecutivi pagati.
- **Morin Rush:** corsa a tempo dal ponte al Molo Italia (partenza e traguardo con device trigger o volume), record personale
  salvato (`RushBestTime:float = 0.0`), premio al primo completamento e al miglioramento del record.
- **Avviso "boss sotto attacco":** a chi è vicino o ha la zona sbloccata, quando un boss viene colpito per la prima volta in una vita.
- **Podio top 10** del server dietro lo spawn (lato città, verso il negozio e Gino, senza coprire il golfo): ordinato per
  reputazione totale; primi 3 con ologramma (`player_reference_device`) e nome, 4°-10° con nome più piccolo e punti su cartelloni.

### 5.6 GUI
- **Uno stile** (`shop_widgets.verse` come base): colori, misure, pulsanti piccoli, per menu NPC, missioni, negozio, noleggio, profilo.
- **Controller:** pulsanti su una griglia, tasto per chiudere, focus verificato; nessun menu blocca il giocatore.
- **Barra del boss** in alto quando si è vicini, con nome; dopo la sconfitta "Torna tra 1:42".
- **Avvisi a colori** per tipo: oro premio, rosso spesa/pericolo, blu informazione, verde sblocco.
- **Profilo** (tasto o NPC): livello, reputazione, boss, zone, missioni, armi sbloccate, record Morin Rush.

## 5.7 Decisioni dopo la revisione del progetto (2026-11-29)

**Dell'utente**
- **Armi:** lo sblocco è **permanente**, ma l'arma si **ricompra a ogni uso** a prezzo pieno (le armi Fortnite non restano tra
  le partite e si perdono quando si viene eliminati). Nessun campo nuovo per le armi possedute.
- **Premi dei boss:** i boss **continuano a regalare** la loro arma (faro epica, Garibaldi e Verdi leggendaria) come oggi,
  e in più la **sbloccano** nel negozio di Gianni.
- **PvP:** **tutti i giocatori alleati contro le Ombre** (una sola squadra di giocatori, niente fuoco amico): nessun giocatore
  può colpirne un altro. Da applicare nelle Impostazioni isola (oggi "TUTTI CONTRO TUTTI") e da verificare con
  `guard_watch.verse` (AddToTeam di Ombre e passanti) perché le squadre restino coerenti. La zona sicura dello spawn resta.

**Scelte mie (correggibili)**
- **Boss eroici:** generatori **separati** accanto ai boss normali; di notte convivono, così la storia non si blocca mai.
- **Giornaliere:** avanzano **in parallelo** alla missione di storia (la stessa eliminazione conta per entrambe); la riga
  OBIETTIVO mostra la missione di storia, le giornaliere si vedono nel pannello missioni e nel profilo con un piccolo contatore.
- **NPC che compaiono e spariscono** (Baciccia, Nando, Carlin, Gegia): le catene di missioni le danno gli **NPC sempre
  presenti**; quelli intermittenti mantengono il ruolo attuale.
- **Morin Rush:** solo **a piedi**; salendo su un mezzo la corsa si annulla con un messaggio.
- **Notte:** un solo `day_sequence_device` per l'isola, quindi vale anche a Garibaldi e Verdi; nella prima versione nessuna
  luce nuova (niente peso sul download), resa dei lampioni da valutare nella prova.

## 6. Ordine di lavoro (ogni passo provato dall'utente prima del successivo)
1. Primi 5 minuti — **fatto in editor, in attesa di prova** (obiettivo nell'HUD, fasci di luce, zona sicura, benvenuto).
2. Base dati e missioni (campi nuovi, NPC, pannello missioni, riga OBIETTIVO) + armeria nel negozio.
3. Regina solo in squadra.
4. Notte delle Ombre e boss eroici.
5. Missioni giornaliere, Morin Rush, avviso boss.
6. Podio.
7. Rifinitura GUI (barra boss, avvisi a colori, profilo, controller).

## 7. Lasciato a chi costruisce
- Elenco preciso di armi disponibili nel catalogo UEFN e loro assegnazione alle missioni.
- Testi delle missioni (corti, concreti, conformi), id delle missioni, numeri di bilanciamento.
- Posizioni esatte di specchi, generatori notturni, partenza/traguardo della corsa, podio (con trace del terreno e senza
  coprire la vista).
- Nomi dei file Verse e struttura interna, nel rispetto degli schemi esistenti (gestori per pulsante, `Fought`, `WriteAndVerify`).
