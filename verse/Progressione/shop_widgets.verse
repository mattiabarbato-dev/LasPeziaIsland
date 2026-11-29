# Pezzi comuni dei menu dei negozi (2026-11-29): pulsante piccolo su misura e riga di colonna.
# Usati da gianni_shop.verse (negozio di Gianni) e gino_rental.verse (noleggio di Gino).
# - I pulsanti Fortnite (button_regular / button_loud) hanno una dimensione fissa grande: qui si usa il `button` base di
#   /UnrealEngine.com/Temporary/UI, che contiene un widget a scelta, con dentro un color_block della misura voluta e il testo.
# - Stato attivo (oro, testo scuro) o spento (grigio, testo chiaro); al passaggio del mouse il colore si schiarisce
#   (HighlightEvent / UnhighlightEvent del button).

using { /Fortnite.com/UI }
using { /UnrealEngine.com/Temporary/UI }
using { /UnrealEngine.com/Temporary/SpatialMath }
using { /Verse.org/Colors }
using { /Verse.org/Simulation }

ShopLabelText<localizes>(Line:string):message = "{Line}"

ShopPanelColor:color = MakeColorFromSRGBValues(14, 20, 32)
ShopRowColor:color = MakeColorFromSRGBValues(30, 40, 58)
ShopHeaderColor:color = MakeColorFromSRGBValues(44, 58, 84)
ShopGold:color = MakeColorFromSRGBValues(255, 204, 51)
ShopGoldHover:color = MakeColorFromSRGBValues(255, 228, 130)
ShopOff:color = MakeColorFromSRGBValues(70, 78, 94)
ShopOffHover:color = MakeColorFromSRGBValues(92, 100, 118)
ShopInk:color = MakeColorFromSRGBValues(14, 20, 32)
ShopCream:color = MakeColorFromSRGBValues(250, 246, 236)
ShopGrey:color = MakeColorFromSRGBValues(190, 196, 206)
ShopGreen:color = MakeColorFromSRGBValues(120, 220, 140)

# Misure (px a 1080p).
ShopColumnWidth:float = 380.0
ShopRowHeight:float = 46.0
ShopButtonHeight:float = 32.0

ShopText(Size:float, TextColor:color)<transacts>:text_block =
    text_block:
        DefaultTextColor := TextColor
        DefaultTextSize := Size
        DefaultShadowOffset := option{vector2{X := 1.0, Y := 1.0}}
        DefaultShadowColor := MakeColorFromSRGBValues(0, 0, 0)
        DefaultShadowOpacity := 0.7

# Testo che va a capo oltre Width px (nome e stato nelle righe delle missioni).
ShopWrapText(Size:float, TextColor:color, Width:float)<transacts>:text_block =
    Widget := ShopText(Size, TextColor)
    set Widget.AutoWrap = true
    set Widget.WrapWidth = Width
    Widget

# Pulsante piccolo: Button va iscritto a OnClick da chi lo usa.
shop_button := class:
    Button<public>:button
    Background:color_block
    Label:text_block
    var Active:logic = true
    var Hovered:logic = false

    # Cambia testo e stato (attivo = oro, spento = grigio).
    Set<public>(Line:string, IsActive:logic):void =
        Label.SetText(ShopLabelText(Line))
        set Active = IsActive
        Paint()

    Paint():void =
        if (Active?):
            Background.SetColor(if (Hovered?) then ShopGoldHover else ShopGold)
            Label.SetTextColor(ShopInk)
        else:
            Background.SetColor(if (Hovered?) then ShopOffHover else ShopOff)
            Label.SetTextColor(ShopCream)

    OnHighlight(Message:widget_message):void =
        set Hovered = true
        Paint()

    OnUnhighlight(Message:widget_message):void =
        set Hovered = false
        Paint()

MakeShopButton(Width:float, Line:string):shop_button =
    Background := color_block{DefaultColor := ShopGold, DefaultOpacity := 1.0, DefaultDesiredSize := vector2{X := Width, Y := ShopButtonHeight}}
    Label := ShopText(16.0, ShopInk)
    Label.SetText(ShopLabelText(Line))
    Label.SetJustification(text_justification.Center)
    Content := overlay:
        Slots := array:
            overlay_slot:
                Widget := Background
                HorizontalAlignment := horizontal_alignment.Fill
                VerticalAlignment := vertical_alignment.Fill
            overlay_slot:
                Widget := Label
                HorizontalAlignment := horizontal_alignment.Center
                VerticalAlignment := vertical_alignment.Center
                Padding := margin{Left := 6.0, Right := 6.0}
    Btn := button{Slot := button_slot{Widget := Content, HorizontalAlignment := horizontal_alignment.Fill, VerticalAlignment := vertical_alignment.Fill}}
    Result := shop_button{Button := Btn, Background := Background, Label := Label}
    Btn.HighlightEvent().Subscribe(Result.OnHighlight)
    Btn.UnhighlightEvent().Subscribe(Result.OnUnhighlight)
    Result

# Riga di una colonna: sfondo, a sinistra il nome (con eventuale riga di stato sotto), a destra prezzo e pulsante.
MakeShopRow(NameBox:widget, PriceText:text_block, Btn:shop_button, Height:float):widget =
    Line := stack_box:
        Orientation := orientation.Horizontal
        Slots := array:
            stack_box_slot{Widget := NameBox, HorizontalAlignment := horizontal_alignment.Left, VerticalAlignment := vertical_alignment.Center, Distribution := option{1.0}}
            stack_box_slot{Widget := PriceText, VerticalAlignment := vertical_alignment.Center, Padding := margin{Left := 8.0, Right := 10.0}}
            stack_box_slot{Widget := Btn.Button, VerticalAlignment := vertical_alignment.Center}
    overlay:
        Slots := array:
            overlay_slot:
                Widget := color_block{DefaultColor := ShopRowColor, DefaultOpacity := 0.92, DefaultDesiredSize := vector2{X := ShopColumnWidth, Y := Height}}
                HorizontalAlignment := horizontal_alignment.Fill
                VerticalAlignment := vertical_alignment.Fill
            overlay_slot:
                Widget := Line
                HorizontalAlignment := horizontal_alignment.Fill
                VerticalAlignment := vertical_alignment.Center
                Padding := margin{Left := 12.0, Right := 7.0}

# Colonna: intestazione (ARMI, MUNIZIONI, MARE...) e righe una sotto l'altra.
MakeShopColumn(Header:string, Rows:[]widget):widget =
    HeaderText := ShopText(18.0, ShopGold)
    HeaderText.SetText(ShopLabelText(Header))
    HeaderBar := overlay:
        Slots := array:
            overlay_slot:
                Widget := color_block{DefaultColor := ShopHeaderColor, DefaultOpacity := 0.95, DefaultDesiredSize := vector2{X := ShopColumnWidth, Y := 30.0}}
                HorizontalAlignment := horizontal_alignment.Fill
                VerticalAlignment := vertical_alignment.Fill
            overlay_slot:
                Widget := HeaderText
                HorizontalAlignment := horizontal_alignment.Left
                VerticalAlignment := vertical_alignment.Center
                Padding := margin{Left := 12.0}
    RowSlots := for (Row : Rows):
        stack_box_slot{Widget := Row, HorizontalAlignment := horizontal_alignment.Fill, Padding := margin{Top := 4.0}}
    stack_box:
        Orientation := orientation.Vertical
        Slots := array{stack_box_slot{Widget := HeaderBar, HorizontalAlignment := horizontal_alignment.Fill}} + RowSlots

# Pannello completo centrato a schermo: titolo, saluto e saldo in alto, colonne affiancate, piede e CHIUDI in basso.
MakeShopPanel(Title:string, Greeting:string, Balance:text_block, Columns:[]widget, Footer:?text_block, CloseBtn:shop_button):canvas =
    TitleText := ShopText(30.0, ShopGold)
    TitleText.SetText(ShopLabelText(Title))
    GreetText := ShopText(18.0, ShopCream)
    GreetText.SetText(ShopLabelText(Greeting))
    TopBar := stack_box:
        Orientation := orientation.Horizontal
        Slots := array:
            stack_box_slot{Widget := GreetText, HorizontalAlignment := horizontal_alignment.Left, VerticalAlignment := vertical_alignment.Center, Distribution := option{1.0}}
            stack_box_slot{Widget := Balance, VerticalAlignment := vertical_alignment.Center, Padding := margin{Left := 16.0}}
    ColumnSlots := for (Index -> Column : Columns):
        stack_box_slot{Widget := Column, VerticalAlignment := vertical_alignment.Top, Padding := margin{Left := if (Index > 0) then 14.0 else 0.0}}
    ColumnsBox := stack_box{Orientation := orientation.Horizontal, Slots := ColumnSlots}
    FooterSlots:[]stack_box_slot = if (F := Footer?) then array{stack_box_slot{Widget := F, HorizontalAlignment := horizontal_alignment.Center, Padding := margin{Top := 10.0}}} else array{}
    Content := stack_box:
        Orientation := orientation.Vertical
        Slots := array{
            stack_box_slot{Widget := TitleText, HorizontalAlignment := horizontal_alignment.Center},
            stack_box_slot{Widget := TopBar, HorizontalAlignment := horizontal_alignment.Fill, Padding := margin{Top := 8.0, Bottom := 10.0}},
            stack_box_slot{Widget := ColumnsBox, HorizontalAlignment := horizontal_alignment.Center}} +
            FooterSlots + array{
            stack_box_slot{Widget := CloseBtn.Button, HorizontalAlignment := horizontal_alignment.Center, Padding := margin{Top := 14.0}}}
    Panel := overlay:
        Slots := array:
            overlay_slot:
                Widget := color_block{DefaultColor := ShopPanelColor, DefaultOpacity := 0.94, DefaultDesiredSize := vector2{X := 10.0, Y := 10.0}}
                HorizontalAlignment := horizontal_alignment.Fill
                VerticalAlignment := vertical_alignment.Fill
            overlay_slot:
                Widget := Content
                HorizontalAlignment := horizontal_alignment.Fill
                VerticalAlignment := vertical_alignment.Fill
                Padding := margin{Left := 22.0, Right := 22.0, Top := 16.0, Bottom := 16.0}
    canvas:
        Slots := array:
            canvas_slot:
                Anchors := anchors{Minimum := vector2{X := 0.5, Y := 0.5}, Maximum := vector2{X := 0.5, Y := 0.5}}
                Alignment := vector2{X := 0.5, Y := 0.5}
                SizeToContent := true
                Widget := Panel
