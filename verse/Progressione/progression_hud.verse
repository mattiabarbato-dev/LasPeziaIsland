# Interfaccia a schermo della progressione, per ogni giocatore:
# - pannello fisso a sinistra: Pila, livello, reputazione e barra verso il livello successivo;
# - avviso centrale animato ("+10 PILA" / "+25 rep" / messaggi informativi), su un fondo scuro semitrasparente;
# - scritta grande animata "NUOVO LIVELLO: ..." al salto di livello.
#
# Leggibilità (richiesta dell'utente 2026-11-28: "alcune scritte sono troppo veloci"):
# - ogni avviso resta a schermo per ReadingTime(testo) = 2 s + 0,06 s per carattere, minimo 4 s, massimo 10 s;
# - entrata 0,35 s e uscita 0,6 s (prima 0,2 s e 0,5 s, con sosta fissa di 1,2 s);
# - gli avvisi NON si sovrappongono più: vanno in CODA e si mostrano uno dopo l'altro. Due eccezioni:
#   (1) un guadagno/spesa con lo stesso titolo di quello a schermo si somma ("GUARDIA ELIMINATA! x2") e allunga la sosta;
#   (2) un messaggio identico a quello a schermo o all'ultimo in coda non si ripete (es. "STRADA CHIUSA" ogni 5 s).
#   La coda tiene al massimo MaxQueuedNotices avvisi: se si riempie si scarta il più vecchio in attesa.
# - le righe lunghe vanno a capo (WrapWidth) e hanno un corpo più piccolo del numero grande della PILA.
#
# L'API UI di Verse non ha scala o trasformazioni di rendering per i widget. Le animazioni usano solo:
# SetTextSize (ingrandimento), SetTextOpacity/SetShadowOpacity/SetOpacity (dissolvenza), SetDesiredSize di un
# color_block trasparente sotto l'avviso (salita verso l'alto) e SetDesiredSize del riempimento della barra.

using { /Fortnite.com/UI }
using { /UnrealEngine.com/Temporary/UI }
using { /UnrealEngine.com/Temporary/SpatialMath }
using { /Verse.org/Colors }
using { /Verse.org/Simulation }

# ---------------------------------------------------------------------------
# Testi (localizzabili). La valuta si chiama "Pila" (in spezzino: i soldi); nel codice resta "Anchors".
# ---------------------------------------------------------------------------
HudAnchorsText<localizes>(Amount:int):message = "Pila: {Amount}"
HudLevelText<localizes>(LevelName:string, Reputation:int, Next:int):message = "{LevelName}  -  {Reputation} / {Next} rep"
HudLevelMaxText<localizes>(LevelName:string, Reputation:int):message = "{LevelName}  -  {Reputation} rep"
NoticeGainAnchorsText<localizes>(Amount:int):message = "+{Amount} PILA"
NoticeSpendAnchorsText<localizes>(Amount:int):message = "-{Amount} PILA"
NoticeRepText<localizes>(Amount:int):message = "+{Amount} rep"
NoticeTitleText<localizes>(Title:string):message = "{Title}"
NoticeLineText<localizes>(Line:string):message = "{Line}"
NoticeTitleCountText<localizes>(Title:string, Count:int):message = "{Title} x{Count}"
HudLevelUpText<localizes>(LevelName:string):message = "NUOVO LIVELLO: {LevelName}!"
HudEmptyText<localizes>:message = ""
HudObjectiveHeadText<localizes>:message = "OBIETTIVO"
HudObjectiveText<localizes>(Line:string):message = "{Line}"

# ---------------------------------------------------------------------------
# Colori e misure (pixel a 1080p)
# ---------------------------------------------------------------------------
HudGoldColor:color = MakeColorFromSRGBValues(255, 204, 51)
HudLevelColor:color = MakeColorFromSRGBValues(240, 236, 226)
HudRepColor:color = MakeColorFromSRGBValues(255, 240, 200)
HudTitleColor:color = MakeColorFromSRGBValues(255, 255, 255)
HudSpendColor:color = MakeColorFromSRGBValues(255, 150, 120)
HudInfoColor:color = MakeColorFromSRGBValues(250, 246, 236)
HudShadowColor:color = MakeColorFromSRGBValues(0, 0, 0)
HudBarBackColor:color = MakeColorFromSRGBValues(20, 20, 24)
HudBackdropColor:color = MakeColorFromSRGBValues(8, 12, 20)

BarWidth:float = 230.0
BarHeight:float = 8.0
NoticeAnchorsSize:float = 46.0
NoticeRepSize:float = 30.0
NoticeTitleSize:float = 38.0
NoticeLineSize:float = 28.0
# Larghezza oltre la quale titolo e riga vanno a capo (px a 1080p).
NoticeWrapWidth:float = 860.0
BannerSize:float = 54.0
NoticeRise:float = 60.0
# Opacità massima del fondo scuro dietro l'avviso (passi di 0,05: vedi OpacityAt).
NoticeBackdropOpacity:float = 0.6

# Tempi di lettura (s).
ReadingBase:float = 2.0
ReadingPerChar:float = 0.06
ReadingMin:float = 4.0
ReadingMax:float = 10.0
NoticeFadeInFrames:int = 11
NoticeFadeOutFrames:int = 18
# Pausa fra un avviso e il successivo in coda.
NoticeGap:float = 0.3
MaxQueuedNotices:int = 6

# Passo delle animazioni: ~30 fotogrammi al secondo.
FrameTime:float = 0.033

# Tempo di lettura per un testo di Chars caratteri: 2 s + 0,06 s/carattere, fra 4 e 10 s.
ReadingTime<public>(Chars:int)<computes>:float =
    Clamp(ReadingBase + ReadingPerChar * IntToFloat(Chars), ReadingMin, ReadingMax)

# Le opacità dell'API accettano solo float "raffinati" fra 0 e 1: un float calcolato non si può passare
# direttamente, quindi si sceglie il letterale più vicino da questa tabella (passi di 0,05).
OpacitySteps:[]type{_X:float where 0.0 <= _X, _X <= 1.0} = array{
    0.0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5,
    0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1.0}

OpacityAt(T:float)<transacts>:type{_X:float where 0.0 <= _X, _X <= 1.0} =
    if (Index := Round[Clamp(T, 0.0, 1.0) * 20.0], Value := OpacitySteps[Index]):
        Value
    else:
        1.0

# Curva di uscita morbida (rallenta alla fine).
EaseOut(T:float)<computes>:float =
    U := 1.0 - Clamp(T, 0.0, 1.0)
    1.0 - U * U

# Ingrandimento con piccolo rimbalzo: 0,7 -> 1,08 -> 1,0 della dimensione finale (più contenuto di prima).
PopScale(T:float)<computes>:float =
    if (T < 0.7):
        0.7 + 0.38 * EaseOut(T / 0.7)
    else:
        1.08 - 0.08 * EaseOut((T - 0.7) / 0.3)

IntToFloat(Value:int)<computes>:float = Value * 1.0

# Larghezza della barra (0..BarWidth) per una reputazione: avanzamento dentro il livello attuale.
BarWidthFor(Reputation:int)<transacts>:float =
    Level := GetReputationLevel(Reputation)
    if (Low := ReputationThresholds[Level], Next := GetNextThreshold[Level], Next > Low):
        BarWidth * Clamp(IntToFloat(Reputation - Low) / IntToFloat(Next - Low), 0.0, 1.0)
    else:
        BarWidth

MakeHudText(Size:float, TextColor:color)<transacts>:text_block =
    text_block:
        DefaultText := HudEmptyText
        DefaultTextColor := TextColor
        DefaultTextSize := Size
        DefaultShadowOffset := option{vector2{X := 2.0, Y := 2.0}}
        DefaultShadowColor := HudShadowColor
        DefaultShadowOpacity := 0.9

# Testo centrato che va a capo oltre NoticeWrapWidth.
# Riga dell'obiettivo nel pannello a sinistra (2026-11-29): allineata a sinistra, va a capo dopo ObjectiveWrapWidth px.
ObjectiveWrapWidth:float = 300.0
MakeObjectiveText(Size:float, TextColor:color)<transacts>:text_block =
    Widget := text_block:
        DefaultText := HudEmptyText
        DefaultTextColor := TextColor
        DefaultTextSize := Size
        DefaultJustification := text_justification.Left
        DefaultShadowOffset := option{vector2{X := 2.0, Y := 2.0}}
        DefaultShadowColor := HudShadowColor
        DefaultShadowOpacity := 0.9
    set Widget.AutoWrap = true
    set Widget.WrapWidth = ObjectiveWrapWidth
    Widget

MakeWrappedText(Size:float, TextColor:color)<transacts>:text_block =
    Widget := text_block:
        DefaultText := HudEmptyText
        DefaultTextColor := TextColor
        DefaultTextSize := Size
        DefaultJustification := text_justification.Center
        DefaultShadowOffset := option{vector2{X := 2.0, Y := 2.0}}
        DefaultShadowColor := HudShadowColor
        DefaultShadowOpacity := 0.9
    set Widget.AutoWrap = true
    set Widget.WrapWidth = NoticeWrapWidth
    Widget

MakeBlock(BlockColor:color, Opacity:type{_X:float where 0.0 <= _X, _X <= 1.0}, Size:vector2)<transacts>:color_block =
    color_block:
        DefaultColor := BlockColor
        DefaultOpacity := Opacity
        DefaultDesiredSize := Size

# ---------------------------------------------------------------------------
# Un avviso in coda
# ---------------------------------------------------------------------------
notice_kind := enum:
    Gain
    Spend
    Info

notice_item := class:
    Kind:notice_kind
    Title:string
    Line:string
    var Anchors:int = 0
    var Reputation:int = 0
    var Count:int = 1

    # Caratteri effettivamente mostrati (per il tempo di lettura).
    ShownChars()<transacts>:int =
        var Chars:int = Title.Length + Line.Length
        if (Count > 1):
            set Chars += 3
        if (Anchors > 0):
            set Chars += 6 + ToString(Anchors).Length
        if (Reputation > 0):
            set Chars += 5 + ToString(Reputation).Length
        Chars

    Duration()<transacts>:float = ReadingTime(ShownChars())

    # Due avvisi si sommano se sono guadagni (o spese) con lo stesso titolo.
    CanMerge(Other:notice_item)<transacts><decides>:void =
        Kind = Other.Kind
        Kind <> notice_kind.Info
        Title = Other.Title

    # Un messaggio informativo identico non si ripete.
    SameInfo(Other:notice_item)<transacts><decides>:void =
        Kind = notice_kind.Info
        Other.Kind = notice_kind.Info
        Title = Other.Title
        Line = Other.Line

    Merge(Other:notice_item):void =
        set Anchors += Other.Anchors
        set Reputation += Other.Reputation
        if (Kind = notice_kind.Gain):
            set Count += 1

# Crea il pannello di un giocatore (i widget si costruiscono qui, non come valori predefiniti dei campi).
MakeProgressionHud(InPlayer:player)<transacts>:progression_hud =
    progression_hud:
        Player := InPlayer
        AnchorsLine := MakeHudText(24.0, HudGoldColor)
        LevelLine := MakeHudText(19.0, HudLevelColor)
        BarBack := MakeBlock(HudBarBackColor, 0.6, vector2{X := BarWidth, Y := BarHeight})
        BarFill := MakeBlock(HudGoldColor, 1.0, vector2{X := 0.0, Y := BarHeight})
        NoticeTitle := MakeWrappedText(NoticeTitleSize, HudTitleColor)
        NoticeAnchors := MakeHudText(NoticeAnchorsSize, HudGoldColor)
        NoticeRep := MakeHudText(NoticeRepSize, HudRepColor)
        NoticeLine := MakeWrappedText(NoticeLineSize, HudInfoColor)
        NoticeBackdrop := MakeBlock(HudBackdropColor, 0.0, vector2{X := 1.0, Y := 1.0})
        NoticeSpacer := MakeBlock(HudShadowColor, 0.0, vector2{X := 1.0, Y := 0.0})
        LevelUpBanner := MakeHudText(BannerSize, HudGoldColor)
        ObjectiveHead := MakeHudText(15.0, HudGoldColor)
        ObjectiveLine := MakeObjectiveText(17.0, HudInfoColor)

progression_hud := class:
    Player<public>:player
    AnchorsLine:text_block
    LevelLine:text_block
    BarBack:color_block
    BarFill:color_block
    NoticeTitle:text_block
    NoticeAnchors:text_block
    NoticeRep:text_block
    NoticeLine:text_block
    NoticeBackdrop:color_block
    NoticeSpacer:color_block
    LevelUpBanner:text_block
    # Obiettivo corrente (2026-11-29): titolino "OBIETTIVO" e una riga, sotto la barra della reputazione.
    ObjectiveHead:text_block
    ObjectiveLine:text_block

    var MaybeRoot:?canvas = false

    # Coda degli avvisi: Current è quello a schermo (fuori dalla coda), HoldUntil il momento in cui inizia a sparire.
    var Queue:[]notice_item = array{}
    var Current:?notice_item = false
    var HoldUntil:float = 0.0
    var RunnerActive:logic = false

    # Stato della barra.
    var BarToken:int = 0
    var BarCurrent:float = 0.0
    var BarLevel:int = 0

    var BannerToken:int = 0

    # -----------------------------------------------------------------------
    # Creazione e rimozione
    # -----------------------------------------------------------------------

    # Crea il pannello e lo aggiunge allo schermo. AnchorX/AnchorY: angolo del pannello (0-1).
    Show<public>(AnchorX:float, AnchorY:float, Reputation:int):void =
        if (MaybeRoot?):
            return
        Bar := overlay:
            Slots := array:
                overlay_slot{Widget := BarBack, HorizontalAlignment := horizontal_alignment.Left, VerticalAlignment := vertical_alignment.Center}
                overlay_slot{Widget := BarFill, HorizontalAlignment := horizontal_alignment.Left, VerticalAlignment := vertical_alignment.Center}
        Panel := stack_box:
            Orientation := orientation.Vertical
            Slots := array:
                stack_box_slot{Widget := AnchorsLine, HorizontalAlignment := horizontal_alignment.Left}
                stack_box_slot{Widget := LevelLine, HorizontalAlignment := horizontal_alignment.Left, Padding := margin{Top := 2.0}}
                stack_box_slot{Widget := Bar, HorizontalAlignment := horizontal_alignment.Left, Padding := margin{Top := 5.0}}
                stack_box_slot{Widget := ObjectiveHead, HorizontalAlignment := horizontal_alignment.Left, Padding := margin{Top := 14.0}}
                stack_box_slot{Widget := ObjectiveLine, HorizontalAlignment := horizontal_alignment.Left, Padding := margin{Top := 1.0}}
        # Avviso centrale: testi su un fondo scuro (overlay: il fondo si adatta al contenuto), ancorato in basso al 40 %
        # dell'altezza (sopra il mirino). Lo spaziatore sotto il riquadro cresce durante l'uscita e lo spinge in alto.
        NoticeTexts := stack_box:
            Orientation := orientation.Vertical
            Slots := array:
                stack_box_slot{Widget := NoticeTitle, HorizontalAlignment := horizontal_alignment.Center, Padding := margin{Bottom := 4.0}}
                stack_box_slot{Widget := NoticeAnchors, HorizontalAlignment := horizontal_alignment.Center}
                stack_box_slot{Widget := NoticeRep, HorizontalAlignment := horizontal_alignment.Center}
                stack_box_slot{Widget := NoticeLine, HorizontalAlignment := horizontal_alignment.Center, Padding := margin{Top := 2.0}}
        NoticeBox := overlay:
            Slots := array:
                overlay_slot{Widget := NoticeBackdrop, HorizontalAlignment := horizontal_alignment.Fill, VerticalAlignment := vertical_alignment.Fill}
                overlay_slot{Widget := NoticeTexts, HorizontalAlignment := horizontal_alignment.Center, VerticalAlignment := vertical_alignment.Center, Padding := margin{Left := 28.0, Right := 28.0, Top := 12.0, Bottom := 14.0}}
        Notice := stack_box:
            Orientation := orientation.Vertical
            Slots := array:
                stack_box_slot{Widget := NoticeBox, HorizontalAlignment := horizontal_alignment.Center}
                stack_box_slot{Widget := NoticeSpacer, HorizontalAlignment := horizontal_alignment.Center}
        Root := canvas:
            Slots := array:
                canvas_slot:
                    Anchors := anchors{Minimum := vector2{X := AnchorX, Y := AnchorY}, Maximum := vector2{X := AnchorX, Y := AnchorY}}
                    Alignment := vector2{X := 0.0, Y := 0.0}
                    SizeToContent := true
                    Widget := Panel
                canvas_slot:
                    Anchors := anchors{Minimum := vector2{X := 0.5, Y := 0.40}, Maximum := vector2{X := 0.5, Y := 0.40}}
                    Alignment := vector2{X := 0.5, Y := 1.0}
                    SizeToContent := true
                    Widget := Notice
                # Banner del livello più in alto (16 %), così non si sovrappone all'avviso centrale.
                canvas_slot:
                    Anchors := anchors{Minimum := vector2{X := 0.5, Y := 0.16}, Maximum := vector2{X := 0.5, Y := 0.16}}
                    Alignment := vector2{X := 0.5, Y := 0.5}
                    SizeToContent := true
                    Widget := LevelUpBanner
        HideNoticeWidgets()
        LevelUpBanner.SetVisibility(widget_visibility.Collapsed)
        # Barra già al valore salvato, senza animazione.
        set BarLevel = GetReputationLevel(Reputation)
        set BarCurrent = BarWidthFor(Reputation)
        SetBar(BarCurrent)
        if (PlayerUI := GetPlayerUI[Player]):
            # InputMode None: il pannello non ruba mai i comandi al giocatore.
            PlayerUI.AddWidget(Root, player_ui_slot{ZOrder := 1, InputMode := ui_input_mode.None})
            set MaybeRoot = option{Root}

    # Toglie il pannello (uscita del giocatore).
    Hide<public>():void =
        if (Root := MaybeRoot?):
            if (PlayerUI := GetPlayerUI[Player]):
                PlayerUI.RemoveWidget(Root)
            set MaybeRoot = false

    # -----------------------------------------------------------------------
    # Pannello fisso e barra
    # -----------------------------------------------------------------------

    # Aggiorna testi e barra (animata) con i valori salvati.
    Refresh<public>(Anchors:int, Reputation:int):void =
        Level := GetReputationLevel(Reputation)
        Name := GetReputationLevelName(Level)
        AnchorsLine.SetText(HudAnchorsText(Anchors))
        if (Next := GetNextThreshold[Level]):
            LevelLine.SetText(HudLevelText(Name, Reputation, Next))
        else:
            LevelLine.SetText(HudLevelMaxText(Name, Reputation))
        set BarToken += 1
        MyToken := BarToken
        spawn{ AnimateBar(MyToken, Reputation) }

    # Testo dell'obiettivo (lo calcola progression_manager dai dati salvati).
    SetObjective<public>(Line:string):void =
        ObjectiveHead.SetText(HudObjectiveHeadText)
        ObjectiveLine.SetText(HudObjectiveText(Line))

    SetBar(Width:float):void =
        BarFill.SetDesiredSize(vector2{X := Clamp(Width, 0.0, BarWidth), Y := BarHeight})

    # Riempimento animato. Al salto di livello: si riempie fino in fondo, si svuota e riparte.
    AnimateBar(MyToken:int, Reputation:int)<suspends>:void =
        NewLevel := GetReputationLevel(Reputation)
        Target := BarWidthFor(Reputation)
        if (NewLevel > BarLevel):
            BarSlide(MyToken, BarCurrent, BarWidth, 12)
            if (BarToken <> MyToken):
                return
            Sleep(0.25)
            if (BarToken <> MyToken):
                return
            set BarCurrent = 0.0
            SetBar(0.0)
            set BarLevel = NewLevel
            Sleep(0.15)
            if (BarToken <> MyToken):
                return
        else if (NewLevel < BarLevel):
            set BarLevel = NewLevel
        BarSlide(MyToken, BarCurrent, Target, 14)

    # Scorre il riempimento da From a To in Frames passi.
    BarSlide(MyToken:int, From:float, To:float, Frames:int)<suspends>:void =
        var T:float = 0.0
        Step := 1.0 / IntToFloat(Max(Frames, 1))
        for (Index := 1..Frames):
            Sleep(FrameTime)
            if (BarToken <> MyToken):
                return
            set T += Step
            Width := From + (To - From) * EaseOut(T)
            set BarCurrent = Width
            SetBar(Width)
        set BarCurrent = To
        SetBar(To)

    # -----------------------------------------------------------------------
    # Avvisi centrali: API pubblica (invariata per i chiamanti)
    # -----------------------------------------------------------------------

    # Guadagno con titolo facoltativo ("GUARDIA ELIMINATA!", "QUEST COMPLETATA!", "" = nessun titolo).
    ShowGain<public>(Anchors:int, Reputation:int, Title:string):void =
        Enqueue(notice_item{Kind := notice_kind.Gain, Title := Title, Line := "", Anchors := Anchors, Reputation := Reputation})

    # Spesa (noleggio, negozio) con titolo facoltativo ("NOLEGGIO MOTOSCAFO"), in rosso chiaro.
    ShowSpend<public>(Anchors:int, Title:string):void =
        Enqueue(notice_item{Kind := notice_kind.Spend, Title := Title, Line := "", Anchors := Anchors})

    # Messaggio informativo (es. "PILA INSUFFICIENTE" / "Ti servono 80 PILA"), senza importi.
    ShowInfo<public>(Title:string, Line:string):void =
        Enqueue(notice_item{Kind := notice_kind.Info, Title := Title, Line := Line})

    # -----------------------------------------------------------------------
    # Coda
    # -----------------------------------------------------------------------

    Enqueue(Item:notice_item):void =
        Now := GetSimulationElapsedTime()
        # 1) Si somma all'avviso a schermo (stesso tipo e titolo) e ne allunga la sosta.
        if (Cur := Current?, Cur.CanMerge[Item]):
            Cur.Merge(Item)
            RenderNotice(Cur)
            set HoldUntil = Max(HoldUntil, Now + Cur.Duration())
            return
        # 2) Messaggio identico a quello a schermo: allunga la sosta invece di ripeterlo.
        if (Cur := Current?, Cur.SameInfo[Item]):
            set HoldUntil = Max(HoldUntil, Now + ReadingMin)
            return
        # 3) Si somma (o si scarta se identico) all'ultimo in coda.
        if (Tail := Queue[Queue.Length - 1]):
            if (Tail.CanMerge[Item]):
                Tail.Merge(Item)
                return
            if (Tail.SameInfo[Item]):
                return
        set Queue += array{Item}
        # Coda troppo lunga: si scarta il più vecchio in attesa (resta l'ultimo, il più attuale).
        if (Queue.Length > MaxQueuedNotices, Rest := Queue.Slice[1]):
            set Queue = Rest
        if (not RunnerActive?):
            set RunnerActive = true
            spawn{ RunQueue() }

    # Mostra gli avvisi uno alla volta finché la coda non è vuota.
    RunQueue()<suspends>:void =
        loop:
            if (Next := Queue[0], Rest := Queue.Slice[1]):
                set Queue = Rest
                set Current = option{Next}
                PlayNotice(Next)
                set Current = false
                Sleep(NoticeGap)
            else:
                set RunnerActive = false
                break

    # Entrata 0,35 s, sosta fino a HoldUntil (tempo di lettura, allungabile dalle somme), uscita 0,6 s.
    PlayNotice(Item:notice_item)<suspends>:void =
        RenderNotice(Item)
        SetNoticeLook(PopScale(0.0), 0.0, 0.0)
        for (Index := 1..NoticeFadeInFrames):
            Sleep(FrameTime)
            T := IntToFloat(Index) / IntToFloat(NoticeFadeInFrames)
            SetNoticeLook(PopScale(T), T, 0.0)
        SetNoticeLook(1.0, 1.0, 0.0)
        set HoldUntil = Max(HoldUntil, GetSimulationElapsedTime() + Item.Duration())
        loop:
            if (GetSimulationElapsedTime() >= HoldUntil):
                break
            Sleep(0.1)
        # Durante l'uscita non si somma più nulla a questo avviso: le novità vanno in coda.
        set Current = false
        for (Index := 1..NoticeFadeOutFrames):
            Sleep(FrameTime)
            T := IntToFloat(Index) / IntToFloat(NoticeFadeOutFrames)
            SetNoticeLook(1.0, 1.0 - T, NoticeRise * EaseOut(T))
        HideNoticeWidgets()

    # Scrive i testi dell'avviso e sceglie quali righe mostrare.
    RenderNotice(Item:notice_item):void =
        if (Item.Title.Length = 0):
            NoticeTitle.SetVisibility(widget_visibility.Collapsed)
        else:
            if (Item.Count > 1):
                NoticeTitle.SetText(NoticeTitleCountText(Item.Title, Item.Count))
            else:
                NoticeTitle.SetText(NoticeTitleText(Item.Title))
            NoticeTitle.SetVisibility(widget_visibility.Visible)
        case (Item.Kind):
            notice_kind.Gain =>
                NoticeAnchors.SetTextColor(HudGoldColor)
                NoticeAnchors.SetText(NoticeGainAnchorsText(Item.Anchors))
                NoticeAnchors.SetVisibility(if (Item.Anchors > 0) then widget_visibility.Visible else widget_visibility.Collapsed)
                NoticeRep.SetText(NoticeRepText(Item.Reputation))
                NoticeRep.SetVisibility(if (Item.Reputation > 0) then widget_visibility.Visible else widget_visibility.Collapsed)
                NoticeLine.SetVisibility(widget_visibility.Collapsed)
            notice_kind.Spend =>
                NoticeAnchors.SetTextColor(HudSpendColor)
                NoticeAnchors.SetText(NoticeSpendAnchorsText(Item.Anchors))
                NoticeAnchors.SetVisibility(widget_visibility.Visible)
                NoticeRep.SetVisibility(widget_visibility.Collapsed)
                NoticeLine.SetVisibility(widget_visibility.Collapsed)
            notice_kind.Info =>
                NoticeAnchors.SetVisibility(widget_visibility.Collapsed)
                NoticeRep.SetVisibility(widget_visibility.Collapsed)
                NoticeLine.SetText(NoticeLineText(Item.Line))
                NoticeLine.SetVisibility(if (Item.Line.Length > 0) then widget_visibility.Visible else widget_visibility.Collapsed)
        NoticeBackdrop.SetVisibility(widget_visibility.Visible)

    HideNoticeWidgets():void =
        NoticeTitle.SetVisibility(widget_visibility.Collapsed)
        NoticeAnchors.SetVisibility(widget_visibility.Collapsed)
        NoticeRep.SetVisibility(widget_visibility.Collapsed)
        NoticeLine.SetVisibility(widget_visibility.Collapsed)
        NoticeBackdrop.SetVisibility(widget_visibility.Collapsed)
        SetNoticeLook(1.0, 0.0, 0.0)

    SetNoticeLook(Scale:float, Opacity:float, Rise:float):void =
        NoticeTitle.SetTextSize(NoticeTitleSize * Scale)
        NoticeAnchors.SetTextSize(NoticeAnchorsSize * Scale)
        NoticeRep.SetTextSize(NoticeRepSize * Scale)
        NoticeLine.SetTextSize(NoticeLineSize * Scale)
        O := OpacityAt(Opacity)
        NoticeTitle.SetTextOpacity(O)
        NoticeAnchors.SetTextOpacity(O)
        NoticeRep.SetTextOpacity(O)
        NoticeLine.SetTextOpacity(O)
        S := OpacityAt(Opacity * 0.9)
        NoticeTitle.SetShadowOpacity(S)
        NoticeAnchors.SetShadowOpacity(S)
        NoticeRep.SetShadowOpacity(S)
        NoticeLine.SetShadowOpacity(S)
        NoticeBackdrop.SetOpacity(OpacityAt(Opacity * NoticeBackdropOpacity))
        NoticeSpacer.SetDesiredSize(vector2{X := 1.0, Y := Rise})

    # -----------------------------------------------------------------------
    # Salita di livello
    # -----------------------------------------------------------------------

    SetBannerLook(Scale:float, Opacity:float):void =
        LevelUpBanner.SetTextSize(BannerSize * Scale)
        LevelUpBanner.SetTextOpacity(OpacityAt(Opacity))
        LevelUpBanner.SetShadowOpacity(OpacityAt(Opacity * 0.9))

    # Comparsa 0,4 s (ingrandimento + dissolvenza), sosta = tempo di lettura (almeno 4 s), dissolvenza in uscita 0,7 s.
    FlashLevelUp<public>(Level:int)<suspends>:void =
        set BannerToken += 1
        MyToken := BannerToken
        Name := GetReputationLevelName(Level)
        LevelUpBanner.SetText(HudLevelUpText(Name))
        SetBannerLook(0.5, 0.0)
        LevelUpBanner.SetVisibility(widget_visibility.Visible)
        for (Index := 1..12):
            Sleep(FrameTime)
            if (BannerToken <> MyToken):
                return
            T := IntToFloat(Index) / 12.0
            SetBannerLook(PopScale(T), T)
        SetBannerLook(1.0, 1.0)
        # "NUOVO LIVELLO: " + nome + "!"
        Sleep(ReadingTime(16 + Name.Length))
        if (BannerToken <> MyToken):
            return
        for (Index := 1..21):
            Sleep(FrameTime)
            if (BannerToken <> MyToken):
                return
            T := IntToFloat(Index) / 21.0
            SetBannerLook(1.0 + 0.06 * T, 1.0 - T)
        if (BannerToken = MyToken):
            LevelUpBanner.SetVisibility(widget_visibility.Collapsed)