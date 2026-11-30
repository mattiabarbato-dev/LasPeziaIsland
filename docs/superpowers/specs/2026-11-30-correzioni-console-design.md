# Correzioni del 2026-11-30: menu per controller, ripari a Garibaldi, scrivania, modalita prova

Segnalazioni dell'utente dopo la prova su console (2026-11-30). Lavoro 1 di 2: il secondo (nuove attivita e minigiochi)
si progetta a parte, dopo queste correzioni.

## Perche
- Su console nessun menu Verse risponde al controller: tastierino della modalita prova, negozio di Gianni, noleggio di Gino,
  pannelli missioni (Nonna Pina, Gino, Bacheche di Garibaldi e Verdi). Il giocatore resta bloccato nel menu e deve uscire
  dall'isola. Prova dell'utente: stesso difetto su tutti i menu.
- In Piazza Garibaldi, arena del Signore delle Ombre, non c'e niente dietro cui ripararsi.
- Sopra la fontana di Piazza Garibaldi si vede una "scrivania" (quasi certamente un dispositivo Verse visibile in gioco).
- La modalita prova non deve piu mettere in pausa i progressi (cambio della decisione del 2026-11-29).

## Obiettivi
1. Ogni menu utilizzabile con controller, mouse e touch, senza possibilita di restare bloccati.
2. Stesse funzioni di oggi: comprare le 44 armi/munizioni, noleggiare, accettare/abbandonare/sostituire missioni,
   attivare/disattivare la modalita prova con il codice di 6 cifre.
3. Ripari realistici nell'arena di Garibaldi.
4. Niente "scrivania" visibile sopra la fontana.
5. In modalita prova PILA, reputazione, sblocchi, boss e missioni contano normalmente.

## Non obiettivi
- Rifare l'aspetto grafico di Fortnite del popup: si accetta lo stile standard.
- Toccare l'HUD (`progression_hud.verse`, InputMode None: non prende comandi, non ha il problema).
- Nuove attivita (lavoro 2).

## Anti-obiettivi (sarebbe un fallimento anche se "funziona")
- Un giocatore che vede i testi del menu di un altro giocatore.
- Un menu che si chiude o si blocca lasciando il controller senza risposta.
- Pagare senza ricevere l'oggetto, o ricevere senza pagare.

## Approcci considerati
- **A. Sistemare i menu Verse attuali** (mai nascondere pulsanti, ricostruire il pannello, chiusura automatica). Scartato:
  sui forum Epic i widget aggiunti con `GetPlayerUI` restano spesso non navigabili col controller anche senza nascondere
  pulsanti; non verificabile senza prova su console a ogni tentativo.
- **B. Popup di Fortnite (`popup_dialog_device`) comandato da Verse. SCELTO dall'utente (2026-11-30).** Dispositivo
  nativo Epic, compatibile col controller. Verse imposta titolo (<= 32 car.), descrizione (<= 350), numero e testo dei
  pulsanti (<= 24 car.) e riceve `RespondingButtonEvent(agent, indice)`, `DismissedEvent`, `TimeOutEvent`.
- **C. Pulsanti fisici nel mondo**, uno per articolo. Scartato: decine di dispositivi per 44 articoli.

## Progetto

### Popup per giocatore (modulo comune)
- I testi del popup sono del dispositivo, non del giocatore: due giocatori sullo stesso popup si sovrascriverebbero.
  Quindi **un popup per giocatore**: una riserva di `popup_dialog_device` (quanti il massimo di giocatori dell'isola,
  da leggere in editor) e un modulo Verse nuovo (es. `popup_menu.verse`) che assegna un popup a ogni giocatore all'ingresso
  e lo libera all'uscita.
- Ogni menu e una macchina a stati sopra quel popup: "pagina" = titolo + descrizione + elenco di pulsanti con un'azione.
  Cambiare pagina = `Hide(Player)`, impostare testi e numero di pulsanti (il numero non cambia su un popup gia aperto),
  `Show(Player)`.
- Ultimo pulsante di ogni pagina sempre CHIUDI (o INDIETRO + CHIUDI). `DismissedEvent` e `TimeOutEvent` chiudono lo stato.
- Il popup deve permettere di muovere il personaggio? No: va bene che blocchi, perche si chiude sempre con un pulsante.
  Si toglie la chiusura per distanza (il giocatore non si muove con il popup aperto); resta la chiusura per inattivita
  tramite il timeout del dispositivo.
- Numero massimo di pulsanti del dispositivo: da verificare in editor (atteso 6). Le pagine si adattano a quel numero.

### Menu da convertire
| Menu | Oggi | Con il popup |
|---|---|---|
| Negozio di Gianni (`gianni_shop.verse`) | 7 schede, 44 righe con COMPRA/BLOCCATA/MANCANO | pagina schede (con "ALTRE" se servono piu pulsanti) → pagina articoli a gruppi (testo del pulsante = nome breve + prezzo; stato e saldo nella descrizione) → acquisto con la stessa logica di `Buy` (pagamento prima, poi concessore) |
| Noleggio di Gino (`gino_rental.verse`) | righe NOLEGGIA/RIPRENDI/TUTTI IN USO + MISSIONI DI GINO | una pagina: un pulsante per mezzo + MISSIONI DI GINO + CHIUDI; stato di ogni mezzo nella descrizione |
| Missioni (`quest_manager.verse`, 4 dispensatori) | righe ACCETTA/ABBANDONA/CONFERMA/FATTA | pagina elenco (a gruppi) → pagina missione con ACCETTA / CONFERMA SOSTITUZIONE / ABBANDONA + INDIETRO |
| Modalita prova (`test_mode.verse`) | tastierino 0-9 a schermo | descrizione con le cifre mascherate; pulsanti a due pagine di cifre (es. 0-4 / 5-9) + CANCELLA/OK; da attivi: DISATTIVA + CHIUDI. Restano codice solo in editor, 3 errori = blocco 5 minuti |

- La logica di gioco (pagamenti, concessori, noleggi, missioni, codice) non cambia: si sostituisce solo l'interfaccia.
- I vecchi widget Verse si tolgono dal codice; `shop_widgets.verse` resta solo se serve ancora a qualcuno.

### Ripari a Piazza Garibaldi (scelta di Claude, proposta all'utente e non contestata)
- Gazebo bianchi del mercato (dalle foto di riferimento: 25-30 gazebo ~3x3 e ~3x5 m a O e NO della fontana) e qualche
  fioriera, come ripari **indistruttibili**, sistemati nell'arena del boss senza chiudere le vie di fuga e senza coprire
  la linea fra arrivo del teletrasporto e fontana.
- Riuso: le fioriere-riparo di Verdi, se adatte. Il gazebo del mercato e un asset nuovo (blender-artist, <= 4k tri,
  2 LOD, UCX semplici) salvo che esista gia un modello riusabile.
- Problema aperto noto: `is_invulnerable` impostato via Python non resta al salvataggio. Va trovato un modo che resti.

### Scrivania sopra la fontana
- Individuare in editor l'attore (candidato: `Missioni_Punto_garibaldi_fontana`, (27500, −150000)) e mettere
  "Visibile in gioco" = DISABILITATO, come per le 5 "scrivanie" del 28/11 (`docs/uefn_arte.md` §58). Niente spostamenti
  ne cancellazioni.

### Modalita prova senza pausa dei progressi
- `test_mode.verse` non chiama piu `SetProgressFrozen`. Le funzioni di blocco in `progression_manager.verse` possono
  restare inutilizzate o essere tolte (scelta del costruttore). Messaggio "progressi in pausa" tolto.
- Annotare nel log decisioni (`docs/decisioni.md`) il cambio rispetto al 2026-11-29.

## Vincoli
- Non avviare mai il gioco: le prove le fa l'utente (su console e PC).
- Non cancellare attori senza conferma; i dispositivi vecchi che non servono si nascondono.
- Testi conformi alle regole Epic ("eliminare", niente premi per like); tutto si paga in PILA.
- Verse in `Fortnite Projects/LasPezia_Island/Content/Progressione/`, copia in `verse/Progressione/` del repo.

## Lasciato al costruttore
- Raggruppamento esatto di schede, articoli e missioni nelle pagine, in base al numero massimo di pulsanti.
- Nomi brevi degli articoli entro 24 caratteri.
- Posizione esatta di gazebo e fioriere nell'arena.

## Da provare (utente, su console e PC)
1. Ogni menu si apre, si scorre e si chiude col controller; nessun blocco.
2. Due giocatori aprono lo stesso menu insieme: ognuno vede i propri testi.
3. Acquisto, noleggio, accettazione e sostituzione di una missione funzionano come prima.
4. Codice della modalita prova inserito col controller; DISATTIVA funziona; i progressi contano.
5. Nessuna scrivania sopra la fontana; i ripari reggono ai colpi.
