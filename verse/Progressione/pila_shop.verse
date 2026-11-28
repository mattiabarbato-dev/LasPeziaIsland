# Negozio a PILA (2026-11-28).
# Il distributore automatico nativo accetta solo legno, pietra, metallo o oro: per pagare in PILA ogni
# articolo è un pulsante (button_device, invisibile in gioco, davanti al suo cartello) + un concessore
# (item_granter_device, consegna all'attivatore) + prezzo + nome.
# Alla pressione: SpendAnchorsWithTitle(Player, Prezzo, "NEGOZIO - <ARTICOLO>"); se il pagamento riesce il
# concessore consegna l'oggetto (GrantItem), altrimenti avviso "PILA INSUFFICIENTE" come nel noleggio.
# Device riusabile: fino a 6 articoli; un articolo con prezzo <= 0 o nome vuoto viene ignorato.
# Campi singoli invece di array: lo strumento MCP non scrive array di riferimenti a device.

using { /Fortnite.com/Devices }
using { /Verse.org/Simulation }
using { /UnrealEngine.com/Temporary/Diagnostics }

# Testo d'interazione del pulsante (max 64 caratteri).
ShopButtonText<localizes>(What:string, Price:int):message = "Compra {What} - {Price} PILA"

# ---------------------------------------------------------------------------
# Un articolo del negozio
# ---------------------------------------------------------------------------
shop_item := class:
    Owner:pila_shop_device
    Button:button_device
    Granter:item_granter_device
    Price:int
    # Nome minuscolo per il testo d'interazione ("pistola"), titolo maiuscolo per l'avviso ("PISTOLA").
    ItemName:string
    ItemTitle:string

    Init():void =
        Button.SetInteractionText(ShopButtonText(ItemName, Price))
        Button.InteractedWithEvent.Subscribe(OnPressed)
        Granter.GrantItemWithCountEvent.Subscribe(OnGranted)

    OnPressed(Agent:agent):void =
        if (Player := player[Agent]):
            # Pagamento fuori da qualsiasi condizione: la spesa deve restare (vedi correzione 2 del noleggio).
            Paid := Owner.Progression.SpendAnchorsWithTitle(Player, Price, "{Owner.ShopTitle} - {ItemTitle}")
            if (Paid?):
                Granter.GrantItem(Agent)
                Print("[Negozio] {ItemName}: venduto per {Price} PILA")
            else:
                Have := Owner.Progression.GetAnchors(Player)
                Owner.Progression.ShowMessage(Player, "PILA INSUFFICIENTE", "Ti servono {Price} PILA (ne hai {Have})")

    # Solo registro: quanti pezzi ha consegnato davvero il concessore (verifica delle quantità).
    OnGranted(Data:tuple(agent, int)):void =
        Print("[Negozio] {ItemName}: consegnati {Data(1)}")

# ---------------------------------------------------------------------------
# Device del negozio
# ---------------------------------------------------------------------------
pila_shop_device<public> := class(creative_device):
    @editable
    Progression:progression_manager = progression_manager{}

    # Prima parte del titolo dell'avviso: "NEGOZIO - PISTOLA".
    @editable
    ShopTitle:string = "NEGOZIO"

    # Articolo 1
    @editable
    Button1:button_device = button_device{}
    @editable
    Granter1:item_granter_device = item_granter_device{}
    @editable
    Price1:int = 50
    @editable
    Name1:string = "pistola"
    @editable
    Title1:string = "PISTOLA"

    # Articolo 2
    @editable
    Button2:button_device = button_device{}
    @editable
    Granter2:item_granter_device = item_granter_device{}
    @editable
    Price2:int = 100
    @editable
    Name2:string = "fucile a pompa"
    @editable
    Title2:string = "FUCILE A POMPA"

    # Articolo 3
    @editable
    Button3:button_device = button_device{}
    @editable
    Granter3:item_granter_device = item_granter_device{}
    @editable
    Price3:int = 150
    @editable
    Name3:string = "fucile d'assalto"
    @editable
    Title3:string = "FUCILE D'ASSALTO"

    # Articolo 4
    @editable
    Button4:button_device = button_device{}
    @editable
    Granter4:item_granter_device = item_granter_device{}
    @editable
    Price4:int = 15
    @editable
    Name4:string = "munizioni leggere"
    @editable
    Title4:string = "MUNIZIONI LEGGERE"

    # Articolo 5
    @editable
    Button5:button_device = button_device{}
    @editable
    Granter5:item_granter_device = item_granter_device{}
    @editable
    Price5:int = 15
    @editable
    Name5:string = "cartucce"
    @editable
    Title5:string = "CARTUCCE"

    # Articolo 6
    @editable
    Button6:button_device = button_device{}
    @editable
    Granter6:item_granter_device = item_granter_device{}
    @editable
    Price6:int = 20
    @editable
    Name6:string = "munizioni medie"
    @editable
    Title6:string = "MUNIZIONI MEDIE"

    var Items:[]shop_item = array{}

    OnBegin<override>()<suspends>:void =
        Candidates := array:
            shop_item{Owner := Self, Button := Button1, Granter := Granter1, Price := Price1, ItemName := Name1, ItemTitle := Title1}
            shop_item{Owner := Self, Button := Button2, Granter := Granter2, Price := Price2, ItemName := Name2, ItemTitle := Title2}
            shop_item{Owner := Self, Button := Button3, Granter := Granter3, Price := Price3, ItemName := Name3, ItemTitle := Title3}
            shop_item{Owner := Self, Button := Button4, Granter := Granter4, Price := Price4, ItemName := Name4, ItemTitle := Title4}
            shop_item{Owner := Self, Button := Button5, Granter := Granter5, Price := Price5, ItemName := Name5, ItemTitle := Title5}
            shop_item{Owner := Self, Button := Button6, Granter := Granter6, Price := Price6, ItemName := Name6, ItemTitle := Title6}
        # Si tengono solo gli articoli configurati (prezzo positivo e nome non vuoto).
        set Items = for (Item : Candidates, Item.Price > 0, Item.ItemName.Length > 0):
            Item
        for (Item : Items):
            Item.Init()
        Print("[Negozio] avviato: {Items.Length} articoli")
