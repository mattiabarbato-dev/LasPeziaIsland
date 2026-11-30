# Sfide tra giocatori: Morin Rush, Regata, Caccia alle ancore (2026-11-30)

Lavoro 2 di 2 della giornata (il primo e `2026-11-30-correzioni-console-design.md`). Sostituisce e allarga la voce
"Morin Rush" del progetto `2026-11-29-esperienza-gioco-design.md` §5.5.

## Perche
L'utente vuole arricchire l'isola con **gare e minigiochi competitivi** in cui i giocatori si sfidano **a chi fa meglio,
senza colpirsi**. Oggi quasi tutto e combattimento contro le Ombre; le sfide danno un motivo diverso per restare,
tornare e giocare con gli amici, e usano i luoghi piu riconoscibili della Morin (passeggiata, golfo, ponte, faro).

## Obiettivi
1. Tre sfide (scelta di Claude, l'utente ha delegato la scelta):
   - **Morin Rush** (a piedi): dal ponte Thaon di Revel al faro del Molo Italia, a tappe.
   - **Regata** (motoscafo): giro di anelli nel golfo, dai pontili, sotto il ponte, attorno al faro, ritorno.
   - **Caccia alle ancore** (a punti): 90 s, ancore dorate che compaiono su passeggiata e Giardini a Mare; vince chi ne
     raccoglie di piu; un'ancora presa da uno sparisce per tutti.
2. **Insieme o da soli nello stesso sistema** (decisione dell'utente): chi entra nella partenza durante il conto alla
   rovescia corre con gli altri (classifica della gara); da solo corre contro il proprio record, che resta salvato.
3. Premi in PILA e record personale salvato fra le partite.

## Non obiettivi
- Combattimento fra giocatori (scartato dall'utente: "senza colpirci"); arene PvP.
- Classifica globale dei giocatori non connessi (Verse non legge i loro dati). Il podio top 10 del server resta un lavoro
  a parte (progetto del 29/11); questo progetto si limita a salvare i record in modo che il podio o un profilo li possano
  mostrare dopo.
- Le altre tre sfide proposte (slalom in surf, cross in moto, sfida alle Ombre): rimandate, ma il sistema deve permettere
  di aggiungerle con dati e volumi, senza riscrivere il codice.

## Anti-obiettivi
- Un giocatore che durante una sfida viene colpito da un altro giocatore, o che usa la sfida per colpire altri.
- Correre da soli che rende come vincere contro altri (correrebbero tutti da soli).
- Una sfida che "si prende" la partita: chi non gioca alla sfida non deve accorgersene, se non vedendo gli altri correre.
- Vincere scorciatoie non previste (saltare tappe, tagliare il golfo via terra).

## Vincoli
- Mai avviare il gioco: prove dell'utente. Non cancellare attori senza conferma.
- Download a ~385/400 MiB: niente asset pesanti; riusare mesh esistenti (anelli, boe, ancore) o modelli piccoli.
- Tutto si paga in PILA; nessun veicolo gratis: la Regata si corre con il proprio motoscafo noleggiato da Gino.
- Testi conformi alle regole Epic; italiano.
- `progression_data` e `<persistable>`: si aggiungono campi solo IN FONDO, con valore predefinito; mai rinominare.
- L'isola oggi e "tutti contro tutti" (il "tutti alleati" e rimandato): la protezione fra giocatori in gara va gestita
  dalla sfida stessa.
- Interfaccia: nessun menu con pulsanti Verse (non funzionano col controller). Avvisi solo con `ShowMessage`/HUD
  (InputMode None) o con il popup del modulo `popup_menu` del lavoro 1 se serve una scelta.

## Approcci considerati
- **A. Dispositivi Gara nativi** (Race Manager + Race Checkpoint) con Verse per record e premi. Scartato: pensati per una
  partita che e tutta una gara; rischio che una sfida prenda la partita e che due sfide non convivano.
- **B. Un unico sistema Verse di sfide. SCELTO dall'utente (2026-11-30).** Partenza, conto alla rovescia, tempi,
  classifica, record e premi in Verse; tappe = volumi; tappa successiva mostrata solo a chi gareggia (come
  `objective_beacons.verse` con AddToShowList).

## Progetto

### Ciclo di una sfida (uguale per tutte)
1. **Partenza:** volume di partenza con cartello ("MORIN RUSH", "REGATA", "CACCIA ALLE ANCORE") e segnalino sulla mappa.
   Entrare apre la **fila**: conto alla rovescia di **10 s** (scelta di Claude), avviso HUD "Partenza tra N".
   Chi entra durante il conto si aggiunge. Chi esce dal volume prima dello zero si toglie.
2. **Requisiti d'ingresso:** Regata solo a bordo di un motoscafo (se no: "Serve un motoscafo: noleggialo da Gino").
   Morin Rush e Caccia: a piedi (se a bordo di un veicolo: avviso, non entra).
3. **Gara:** a ogni partecipante si mostra solo la tappa successiva (fascio/segnalino per giocatore). Tempo dal "VIA".
4. **Fine:** all'ultima tappa (o allo scadere dei 90 s per la Caccia). Classifica della gara via HUD a tutti i
   partecipanti; record personale aggiornato e annunciato ("NUOVO RECORD!").
5. **Ritiro:** morte, uscita dall'isola, scendere dal motoscafo nella Regata, o **tempo massimo** superato (scelta di Claude:
   3 min Rush, 4 min Regata) = ritirato, nessun premio. Una sola sfida per volta per giocatore.
6. Mentre una gara e in corso, Morin Rush e Regata possono riaprire la fila per altri (gare indipendenti in parallelo:
   le tappe si mostrano per giocatore). La **Caccia** invece ha **una gara alla volta**: la fila resta chiusa
   ("Caccia in corso: N s") finche la gara non finisce (scelta di Claude: i punti ancora sono condivisi).
7. **Acqua e respawn:** chi cade in acqua nella Rush nuota e continua (nuotare e piu lento: nessuna scorciatoia). Nella
   Regata scendere dal motoscafo = ritiro. Eliminazione (improbabile da invulnerabili, es. tempesta/caduta) = ritiro.
   Nessun teletrasporto di recupero nelle sfide (scelta di Claude).
8. Tutte e tre le sfide stanno nella mappa principale (passeggiata, Molo Italia e golfo sono lo stesso spazio, senza
   teletrasporti: il faro e a UE (67400, 32600)).

### Protezione fra giocatori (scelta di Claude, da confermare in prova)
- Durante la sfida il partecipante e **invulnerabile** (`SetVulnerability(false)`, come in modalita prova) e viene
  ripristinato alla fine o al ritiro.
- Se un partecipante **elimina** qualcuno (giocatore o Ombra) durante la sfida, la sua gara e **annullata** ("Gara
  annullata: in sfida niente armi") e le eliminazioni non danno premi ne contano per le missioni. Cosi l'invulnerabilita
  non diventa un vantaggio per combattere.
- Convivenza con la modalita prova (che usa anch'essa `SetVulnerability`): alla fine della sfida la vulnerabilita si
  ripristina solo se il giocatore NON e in modalita prova (`test_mode_device.IsActive`). Scelta di Claude.

### Le tre sfide
| Sfida | Partenza | Tappe | Fine | Tempo massimo |
|---|---|---|---|---|
| Morin Rush | imbocco del ponte lato passeggiata (origine 0,0,0) | 8-10 volumi lungo la passeggiata e il Molo Italia, a terra | volume al faro rosso | 3 min |
| Regata | specchio d'acqua davanti al noleggio di Gino | 8-12 anelli in acqua: pontili, sotto il ponte, attorno al faro, ritorno | anello d'arrivo vicino alla partenza | 4 min |
| Caccia alle ancore | Giardini a Mare, vicino al gazebo | nessuna: 30 punti ancora fissi su passeggiata e Giardini, **12 attivi** per gara scelti a caso | 90 s | 90 s |

- Tappe in ordine obbligato: si conta solo la tappa successiva (niente scorciatoie).
- Caccia: un'ancora presa sparisce per tutti i partecipanti di quella gara; classifica per numero di ancore, a parita
  vince chi ha preso l'ultima prima. Le ancore sono visibili solo ai partecipanti (dove possibile) o mostrate solo
  durante la gara.

### Premi (scelta di Claude)
| | Morin Rush | Regata | Caccia |
|---|---|---|---|
| Arrivo (o fine Caccia con >= 1 ancora) | 10 PILA | 10 PILA | 1 PILA per ancora |
| 1° posto con almeno 2 **arrivati** (Caccia: almeno 2 con >= 1 ancora) | +20 PILA | +20 PILA | +20 PILA |
| Nuovo record personale | +15 PILA | +15 PILA | +15 PILA |
| Reputazione | +5 rep all'arrivo | +5 | +5 |
- Limite: premi pieni per le prime **5 sfide concluse ogni ora** (scelta di Claude) per giocatore; dopo, solo record e
  classifica. Evita di "fare PILA" ripetendo a oltranza.
- Gara da soli: niente bonus del 1° posto (rende meno di una vittoria contro altri).

### Dati salvati (in fondo a `progression_data`)
- Un record per sfida, in centesimi di secondo per le gare (`RushBestTime` del progetto del 29/11 non e mai stato creato:
  verificato il 2026-11-30, nessun campo da migrare) e in
  ancore per la Caccia: es. `ChallengeBest:[string]int = map{}` con chiavi "rush", "regata", "ancore"; 0 = nessun record.
  Il costruttore verifica se una mappa e ammessa nel persistable; se no, tre campi interi.
- Il contatore orario dei premi non si salva (vale nella partita).

### Missioni collegate
- `quest_manager` ha gia previsto "completa Morin Rush sotto un tempo": evento `NotifyChallengeFinished(Player, Id, Score)`
  per missioni future. In questo lavoro si aggiunge solo l'evento, non missioni nuove.

## Lasciato al costruttore
- Posizione esatta di tappe, anelli e punti ancora (rispettando i percorsi descritti, con trace del terreno/acqua).
- Mesh di anelli, boe, ancore: riuso o modelli piccoli (<= 2k tri, 1 materiale); l'ancora dorata puo derivare da quella
  vicino al ponte.
- Modo di mostrare le ancore solo ai partecipanti (prop mostrati/nascosti, segnalatori per giocatore, o volumi + effetto).
- Testi esatti degli avvisi, brevi.

## Da provare (utente)
1. Da solo: Morin Rush e Regata dall'inizio alla fine, tempo e "NUOVO RECORD!"; rientrando in un'altra partita il record c'e ancora.
2. In due: si parte insieme, classifica 1°/2°, il primo prende il bonus.
3. Durante la gara non si viene colpiti; eliminare qualcuno annulla la gara.
4. Regata senza motoscafo: non si entra. Scendere dal motoscafo: ritirato.
5. Caccia: un'ancora presa sparisce anche per l'altro; a 90 s classifica.
6. Chi non partecipa non vede tappe, anelli attivi o ancore e puo giocare normalmente.
