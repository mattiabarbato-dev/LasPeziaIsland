# Progressione: ancore d'oro, reputazione, noleggio, quest, boss

Richiesta dell'utente del 2026-11-27. Si riapre il lavoro sulla modalità di gioco, che CLAUDE.md §1 dava come rimandata.
Si costruisce in Verse (verse-dev) e con i device (uefn-builder), una tappa alla volta. Ogni tappa la prova l'utente.

## Decisioni dell'utente (2026-11-27)
- **Salvataggio:** ancore, reputazione e sblocchi restano salvati tra una partita e l'altra (dati persistenti Verse).
- **Veicoli:** noleggio a ogni uso, pagato in ancore. I veicoli liberi di oggi diventano a noleggio.
- **Piazza Garibaldi:** si sblocca per ogni giocatore completando la quest "Benvenuto in città".
- Restano in vigore il PvP tutti contro tutti, la sessione aperta e il piccone.

## Sistemi
1. **Ancore d'oro (valuta).** Contatore visibile a schermo.
   Si guadagnano così (valori iniziali, da bilanciare):
   - guardia eliminata: 10
   - quest: 50-150
   - boss: 500
2. **Reputazione (esperienza).** Punti per ogni azione e 4 livelli, ciascuno con un premio:
   - **Turista:** livello iniziale.
   - **Foresto:** 500 punti.
   - **Spezzino:** 1500 punti.
   - **Leggenda del Golfo:** 4000 punti.

   Premi proposti: sconto sul noleggio, arma iniziale migliore, titolo nel messaggio a schermo.
   Si valuta anche il device Accolades, che dà XP Fortnite vera.
3. **Noleggio veicoli.** Un banco di noleggio vicino allo spawn, con prezzi iniziali:
   - surf: 20
   - moto da cross: 40
   - motoscafo: 80

   Pagando, il veicolo compare nel suo punto. Se il giocatore non ha abbastanza ancore, appare un messaggio.
4. **Quest degli NPC.** Alcuni passanti diventano committenti, con dialogo e obiettivo tracciato a schermo. Prima serie:
   - "Benvenuto in città": parla con il committente vicino allo spawn ed elimina 3 guardie sulla passeggiata. Sblocca Piazza Garibaldi.
   - Ancore sparse: raccogli N ancore lungo il lungomare.
   - Giro in barca: porta il motoscafo fino al faro del Molo Italia.
5. **Boss del faro.** Una guardia speciale sul Molo Italia, con tanta vita, una scorta e un'arma forte.
   - Ricompensa: arma rara, 500 ancore e tanta reputazione.
   - Ricomparsa con tempo lungo.
6. **Sblocco di Garibaldi.** Il teletrasporto delle strisce funziona solo per chi ha completato la quest. Per gli altri, un messaggio spiega cosa fare.

## Tappe
1. Ancore e reputazione: dati persistenti, interfaccia a schermo, guadagno per ogni guardia eliminata.
2. Noleggio veicoli.
3. Quest degli NPC e sblocco di Garibaldi.
4. Boss del faro.

## Regole
Valgono per tutto il lavoro:
- Non avviare mai il gioco: i test li fa l'utente.
- Salvare dopo ogni passo.
- Non cancellare attori senza conferma.
