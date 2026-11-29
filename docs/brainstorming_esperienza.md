# Brainstorming: GUI ed esperienza di gioco (2026-11-29)

Punto di partenza: isola con passeggiata, faro/Molo Italia, Piazza Garibaldi e Piazza Verdi (teletrasporto),
PILA + reputazione persistenti, 3 boss (ricomparsa 2 min), negozio di Gianni, noleggio di Gino, NPC informatori,
passanti, casse che si rigenerano, popup di benvenuto, pannello HUD e coda di avvisi.

## Cosa dicono Epic e le mappe che funzionano

- **Discover premia l'ingaggio:** tempo di gioco, tasso di abbandono (bounce) e "partite di qualità" contano più di tutto.
  Una "partita impegnata" è quella che supera i 5 minuti, quindi **i primi 5 minuti decidono quasi tutto**.
- **Onboarding (Epic):** le meccaniche importanti vanno messe davanti al giocatore appena compare. Non bisogna nascondere ciò
  che serve all'inizio, né rendere il tutorial difficile, né aprire con pubblicità. Meglio percorsi ramificati.
- **Navigazione (Epic):** il giocatore non deve mai avere dubbi su dove andare, e non devono esserci vicoli ciechi.
- **Mappe più giocate (tycoon, RPG come Aetheria, pesca come Catch It):** il ciclo è "obiettivo breve → premio → sblocco",
  con progressione che fa tornare ogni giorno, soglia d'ingresso bassa e un tema riconoscibile che rende unico il genere.
- **Missioni:** testi corti e concreti ("Elimina 5 Ombre", non frasi lunghe), obiettivo sempre visibile a schermo,
  missioni in catena con la successiva proposta subito dopo.
- **UI in UEFN:** menu modulari separati dalla logica, stati chiari (sfoglia / compra / esaurito), prova su schermi diversi.
  **Il problema più segnalato è il controller:** il focus si perde all'apertura dei menu e i pulsanti non allineati su una
  griglia sono difficili da raggiungere. Va provato su console.

## Idee per la nostra mappa

### A. I primi 5 minuti (priorità massima per Discover)
1. **Obiettivo sempre visibile** in alto a sinistra sotto la PILA: "Prossimo: parla con Nonna Pina", "Ombre sulla
   passeggiata 2/5", "Sconfiggi il Capo delle Ombre al faro". Si aggiorna da solo, una riga.
2. **Popup di benvenuto più corto:** 2 righe e un pulsante, il resto lo spiegano gli NPC mentre si gioca.
3. **Guida nel mondo** verso l'obiettivo: colonna di luce (device Faro/Beacon) sull'NPC o sul boss da raggiungere,
   oltre ai segnalini della minimappa (che sopra la testa non si vedono).
4. **Primo premio entro 60 secondi:** prima Ombra o prima cassa vicino allo spawn, con l'avviso "+PILA" che insegna
   a cosa serve la valuta.
5. **Zona sicura allo spawn e ai negozi:** niente danni da altri giocatori dove si compra e si noleggia.

### B. Interfaccia
1. **Uno stile unico** per tutti i pannelli (colori e misure di `shop_widgets.verse`): popup, informatori, avvisi, menu.
2. **Controller e tastiera:** pulsanti in griglia, tasto per chiudere (TriggeringInputAction), prova su console.
3. **Barra del boss e timer di ricomparsa:** vicino al boss, barra in alto con il nome. Dopo la sconfitta, "Torna tra 1:42".
4. **Avvisi a colori per tipo:** oro = premio, rosso = spesa o pericolo, blu = informazione, verde = sblocco.
5. **Negozio più vivo:** riga evidenziata e suono a ogni acquisto, "ACQUISTATO ✓" per un secondo, saldo che scende con
   un'animazione.
6. **Schermata "Il tuo profilo"** (tasto o NPC): livello, barra della reputazione verso "Spezzino Vero", boss sconfitti,
   zone sbloccate, collezione.

### C. Ciclo di gioco e ritorno
1. **Ancore dorate da collezionare** (idea originale del progetto): 30 nascoste fra le zone, premio ogni 10 e a
   collezione completa. Spinge a esplorare la mappa, che è il nostro punto forte.
2. **Cartoline della Spezia:** punti panoramici reali (ponte, faro, Garibaldi, Verdi) che sbloccano una riga di
   storia vera e una cartolina nel profilo. Unisce realismo ed esplorazione.
3. **Missioni giornaliere:** 3 al giorno, brevi ("Elimina 10 Ombre", "Noleggia il motoscafo", "Trova 2 ancore"), pagate
   in PILA. Danno un motivo per tornare domani. Regole Epic: niente premi per like o preferiti.
4. **Morin Rush come attività:** la corsa a tempo dal ponte al Molo Italia, ripetibile, con record personale e classifica.
5. **Boss in cooperativa:** avviso "Il Capo è sotto attacco" a chi è vicino, per chiamare aiuto. Il premio resta solo a
   chi combatte.
6. **Prossima zona:** Via del Prione (alternativa già studiata), sbloccata dalla Regina degli Specchi.

### D. Multigiocatore
1. **Cooperativo contro le Ombre come modalità base**, combattimento fra giocatori solo in zone dichiarate o spento.
2. **Classifica settimanale** (PILA guadagnata, boss sconfitti, record di Morin Rush).

### E. Misurare
1. **Device Analytics** su spawn, primo NPC, primo boss e teletrasporti, per vedere dove i giocatori abbandonano.
2. **Prove con amici** su PC e console (il controller è il punto debole tipico), più il canale Discord di Epic per
   trovare tester.

## Fonti
- Epic, [How Discover works](https://dev.epicgames.com/documentation/fortnite/how-discover-works-in-fortnite)
- Epic, [Introducing players to your island (onboarding)](https://www.fortnite.com/news/introducing-players-to-your-new-fortnite-creative-island-and-map)
- Epic, [Level design best practices](https://dev.epicgames.com/documentation/fortnite/level-design-best-practices-in-fortnite-creative)
- Epic, [In-game user interfaces in UEFN](https://dev.epicgames.com/documentation/fortnite/ingame-user-interfaces-in-unreal-editor-for-fortnite)
- Epic, [Custom UI for in-island shops](https://dev.epicgames.com/documentation/fortnite/building-custom-ui-for-in-island-transactions-in-fortnite)
- Epic, [Spino Survival: responsive UI](https://www.fortnite.com/news/building-responsive-ui-and-dinosaur-systems-in-uefn-for-spino-survival)
- Epic, [Questing system overview](https://dev.epicgames.com/documentation/fortnite/questing-system-overview-in-fortnite)
- Epic, [Coolisushi: building an RPG (Aetheria)](https://www.fortnite.com/news/coolisushi-on-building-an-rpg-with-uefn)
- Epic, [Catch It: progression-driven fishing](https://www.fortnite.com/news/catch-it-brings-a-progression-driven-fishing-adventure-to-fortnite)
- Forum Epic, [A big review of the Verse UI](https://forums.unrealengine.com/t/a-big-review-of-the-verse-ui-and-ui-problems/1686931)
- Forum Epic, [UI loses focus on consoles](https://forums.unrealengine.com/t/ui-widgets-lose-input-focus-on-consoles-causing-a-player-softlock/2608629)
- Forum Epic, [Discover Update, Nov 2026](https://forums.unrealengine.com/t/discover-update-and-new-trending-row-nov-2026/2854196)
- games.gg, [Tycoon in testa alle classifiche](https://games.gg/it/news/fortnite-creative-il-genere-che-ha-finalmente-conquistato-i-giocatori/)
- Cabbage Systems, [Fortnite games analysis](https://coda.io/@cabbage-systems/mondrian/fortnite-games-for-foreign-audiences-1)
- UEFN Central, [Quest system](https://uefncentral.com/tutorials/how-to-make-a-quest-system)
