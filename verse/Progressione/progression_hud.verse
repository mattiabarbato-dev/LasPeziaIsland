# Interfaccia a schermo della progressione, per ogni giocatore:
# - pannello fisso in alto a sinistra: Pila, livello, reputazione e barra verso il livello successivo;
# - avviso centrale animato a ogni guadagno ("+10 PILA" / "+25 rep"), cumulativo se le eliminazioni sono ravvicinate;
# - scritta grande animata "NUOVO LIVELLO: ..." al salto di livello.
#
# L'API UI di Verse non ha scala o trasformazioni di rendering per i widget. Le animazioni usano solo:
# SetTextSize (ingrandimento), SetTextOpacity/SetShadowOpacity (dissolvenza), SetDesiredSize di un
# color_block trasparente sotto il testo (salita verso l'alto) e SetDesiredSize del riempimento della barra.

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

# ---------------------------------------------------------------------------
# Colori e misure (pixel a 1080p)
# ---------------------------------------------------------------------------
HudGoldColor:color = MakeColorFromSRGBValues(255, 204, 51)
HudLevelColor:color = MakeColorFromSRGBValues(240, 236, 226)
HudRepColor:color = MakeColorFromSRGBValues(255, 240, 200)
HudTitleColor:color = MakeColorFromSRGBValues(255, 255, 255)
HudSpendColor:color = MakeColorFromSRGBValues(255, 140, 110)
HudShadowColor:color = MakeColorFromSRGBValues(0, 0, 0)
HudBarBackColor:color = MakeColorFromSRGBValues(20, 20, 24)

BarWidth:float = 230.0
BarHeight:float = 8.0
NoticeAnchorsSize:float = 46.0
NoticeRepSize:float = 30.0
NoticeTitleSize:float = 40.0
BannerSize:float = 54.0
NoticeRise:float = 70.0

# Passo delle animazioni: ~30 fotogrammi al secondo.
FrameTime:float = 0.033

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

# Ingrandimento con piccolo rimbalzo: 0,6 -> 1,15 -> 1,0 della dimensione finale.
PopScale(T:float)<computes>:float =
    if (T < 0.7):
        0.6 + 0.55 * EaseOut(T / 0.7)
    else:
        1.15 - 0.15 * EaseOut((T - 0.7) / 0.3)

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
        DefaultShadowOpacity := 0.85

MakeBlock(BlockColor:color, Opacity:type{_X:float where 0.0 <= _X, _X <= 1.0}, Size:vector2)<transacts>:color_block =
    color_block:
        DefaultColor := BlockColor
        DefaultOpacity := Opacity
        DefaultDesiredSize := Size

# Crea il pannello di un giocatore (i widget si costruiscono qui, non come valori predefiniti dei campi).
MakeProgressionHud(InPlayer:player)<transacts>:progression_hud =
    progression_hud:
        Player := InPlayer
        AnchorsLine := MakeHudText(22.0, HudGoldColor)
        LevelLine := MakeHudText(17.0, HudLevelColor)
        BarBack := MakeBlock(HudBarBackColor, 0.6, vector2{X := BarWidth, Y := BarHeight})
        BarFill := MakeBlock(HudGoldColor, 1.0, vector2{X := 0.0, Y := BarHeight})
        NoticeTitle := MakeHudText(NoticeTitleSize, HudTitleColor)
        NoticeAnchors := MakeHudText(NoticeAnchorsSize, HudGoldColor)
        NoticeRep := MakeHudText(NoticeRepSize, HudRepColor)
        NoticeSpacer := MakeBlock(HudShadowColor, 0.0, vector2{X := 1.0, Y := 0.0})
        LevelUpBanner := MakeHudText(BannerSize, HudGoldColor)

progression_hud := class:
    Player<public>:player
    AnchorsLine:text_block
    LevelLine:text_block
    BarBack:color_block
    BarFill:color_block
    NoticeTitle:text_block
    NoticeAnchors:text_block
    NoticeRep:text_block
    NoticeSpacer:color_block
    LevelUpBanner:text_block

    var MaybeRoot:?canvas = false

    # Stato dell'avviso centrale. Il token fa terminare un'animazione vecchia quando ne parte una nuova.
    var NoticeToken:int = 0
    var NoticeActive:logic = false
    var NoticeIsSpend:logic = false
    var AccAnchors:int = 0
    var AccReputation:int = 0
    # Titolo dell'avviso in corso e quante volte si è ripetuto ("GUARDIA ELIMINATA! x3").
    var AccTitle:string = ""
    var AccTitleCount:int = 0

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
        # Avviso centrale: ancorato in basso al 38 % dell'altezza (sopra il mirino). Lo spaziatore sotto
        # i testi cresce durante l'uscita e li spinge verso l'alto.
        Notice := stack_box:
            Orientation := orientation.Vertical
            Slots := array:
                stack_box_slot{Widget := NoticeTitle, HorizontalAlignment := horizontal_alignment.Center, Padding := margin{Bottom := 2.0}}
                stack_box_slot{Widget := NoticeAnchors, HorizontalAlignment := horizontal_alignment.Center}
                stack_box_slot{Widget := NoticeRep, HorizontalAlignment := horizontal_alignment.Center}
                stack_box_slot{Widget := NoticeSpacer, HorizontalAlignment := horizontal_alignment.Center}
        Root := canvas:
            Slots := array:
                canvas_slot:
                    Anchors := anchors{Minimum := vector2{X := AnchorX, Y := AnchorY}, Maximum := vector2{X := AnchorX, Y := AnchorY}}
                    Alignment := vector2{X := 0.0, Y := 0.0}
                    SizeToContent := true
                    Widget := Panel
                canvas_slot:
                    Anchors := anchors{Minimum := vector2{X := 0.5, Y := 0.38}, Maximum := vector2{X := 0.5, Y := 0.38}}
                    Alignment := vector2{X := 0.5, Y := 1.0}
                    SizeToContent := true
                    Widget := Notice
                canvas_slot:
                    Anchors := anchors{Minimum := vector2{X := 0.5, Y := 0.24}, Maximum := vector2{X := 0.5, Y := 0.24}}
                    Alignment := vector2{X := 0.5, Y := 0.5}
                    SizeToContent := true
                    Widget := LevelUpBanner
        NoticeTitle.SetVisibility(widget_visibility.Collapsed)
        NoticeAnchors.SetVisibility(widget_visibility.Collapsed)
        NoticeRep.SetVisibility(widget_visibility.Collapsed)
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
    # Avviso centrale di guadagno / spesa
    # -----------------------------------------------------------------------

    # Guadagno con titolo facoltativo ("GUARDIA ELIMINATA!", "QUEST COMPLETATA!", "" = nessun titolo).
    # Se l'avviso precedente è ancora a schermo con lo STESSO titolo, i valori si sommano ("+20", "+30")
    # e il titolo conta le ripetizioni ("GUARDIA ELIMINATA! x2"). Con un titolo diverso l'avviso riparte da zero.
    ShowGain<public>(Anchors:int, Reputation:int, Title:string):void =
        if (NoticeActive? and not NoticeIsSpend?, AccTitle = Title):
            set AccAnchors += Anchors
            set AccReputation += Reputation
            set AccTitleCount += 1
        else:
            set AccAnchors = Anchors
            set AccReputation = Reputation
            set AccTitle = Title
            set AccTitleCount = 1
        set NoticeIsSpend = false
        ShowTitle()
        NoticeAnchors.SetTextColor(HudGoldColor)
        NoticeAnchors.SetText(NoticeGainAnchorsText(AccAnchors))
        NoticeRep.SetText(NoticeRepText(AccReputation))
        NoticeAnchors.SetVisibility(if (AccAnchors > 0) then widget_visibility.Visible else widget_visibility.Collapsed)
        NoticeRep.SetVisibility(if (AccReputation > 0) then widget_visibility.Visible else widget_visibility.Collapsed)
        StartNotice()

    # Spesa (noleggio, tappa 2): stesso avviso, in rosso chiaro, con titolo facoltativo ("NOLEGGIO MOTOSCAFO")
    # e senza cumulo con i guadagni.
    ShowSpend<public>(Anchors:int, Title:string):void =
        if (NoticeActive? and NoticeIsSpend?, AccTitle = Title):
            set AccAnchors += Anchors
        else:
            set AccAnchors = Anchors
        set AccReputation = 0
        set AccTitle = Title
        set AccTitleCount = 1
        set NoticeIsSpend = true
        ShowTitle()
        NoticeAnchors.SetTextColor(HudSpendColor)
        NoticeAnchors.SetText(NoticeSpendAnchorsText(AccAnchors))
        NoticeAnchors.SetVisibility(widget_visibility.Visible)
        NoticeRep.SetVisibility(widget_visibility.Collapsed)
        StartNotice()

    # Messaggio informativo (es. "PILA INSUFFICIENTE" / "Ti servono 80 PILA"): stessa animazione, senza importi.
    ShowInfo<public>(Title:string, Line:string):void =
        set AccAnchors = 0
        set AccReputation = 0
        set AccTitle = Title
        set AccTitleCount = 1
        set NoticeIsSpend = true
        ShowTitle()
        NoticeAnchors.SetTextColor(HudSpendColor)
        NoticeAnchors.SetText(NoticeLineText(Line))
        NoticeAnchors.SetVisibility(if (Line.Length > 0) then widget_visibility.Visible else widget_visibility.Collapsed)
        NoticeRep.SetVisibility(widget_visibility.Collapsed)
        StartNotice()

    ShowTitle():void =
        if (AccTitle.Length = 0):
            NoticeTitle.SetVisibility(widget_visibility.Collapsed)
        else:
            if (AccTitleCount > 1):
                NoticeTitle.SetText(NoticeTitleCountText(AccTitle, AccTitleCount))
            else:
                NoticeTitle.SetText(NoticeTitleText(AccTitle))
            NoticeTitle.SetVisibility(widget_visibility.Visible)

    StartNotice():void =
        set NoticeToken += 1
        set NoticeActive = true
        MyToken := NoticeToken
        spawn{ RunNotice(MyToken) }

    SetNoticeLook(Scale:float, Opacity:float, Rise:float):void =
        NoticeTitle.SetTextSize(NoticeTitleSize * Scale)
        NoticeAnchors.SetTextSize(NoticeAnchorsSize * Scale)
        NoticeRep.SetTextSize(NoticeRepSize * Scale)
        O := OpacityAt(Opacity)
        NoticeTitle.SetTextOpacity(O)
        NoticeAnchors.SetTextOpacity(O)
        NoticeRep.SetTextOpacity(O)
        S := OpacityAt(Opacity * 0.85)
        NoticeTitle.SetShadowOpacity(S)
        NoticeAnchors.SetShadowOpacity(S)
        NoticeRep.SetShadowOpacity(S)
        NoticeSpacer.SetDesiredSize(vector2{X := 1.0, Y := Rise})

    # Comparsa 0,2 s (ingrandimento con rimbalzo + dissolvenza in entrata), sosta 1,2 s,
    # uscita 0,5 s (sale di NoticeRise pixel e svanisce). Ogni passo controlla il token.
    RunNotice(MyToken:int)<suspends>:void =
        SetNoticeLook(0.6, 0.0, 0.0)
        var T:float = 0.0
        for (Index := 1..6):
            Sleep(FrameTime)
            if (NoticeToken <> MyToken):
                return
            set T += 1.0 / 6.0
            SetNoticeLook(PopScale(T), T, 0.0)
        SetNoticeLook(1.0, 1.0, 0.0)
        Sleep(1.2)
        if (NoticeToken <> MyToken):
            return
        set T = 0.0
        for (Index := 1..15):
            Sleep(FrameTime)
            if (NoticeToken <> MyToken):
                return
            set T += 1.0 / 15.0
            SetNoticeLook(1.0, 1.0 - T, NoticeRise * EaseOut(T))
        if (NoticeToken = MyToken):
            NoticeTitle.SetVisibility(widget_visibility.Collapsed)
            NoticeAnchors.SetVisibility(widget_visibility.Collapsed)
            NoticeRep.SetVisibility(widget_visibility.Collapsed)
            SetNoticeLook(1.0, 0.0, 0.0)
            set NoticeActive = false

    # -----------------------------------------------------------------------
    # Salita di livello
    # -----------------------------------------------------------------------

    SetBannerLook(Scale:float, Opacity:float):void =
        LevelUpBanner.SetTextSize(BannerSize * Scale)
        LevelUpBanner.SetTextOpacity(OpacityAt(Opacity))
        LevelUpBanner.SetShadowOpacity(OpacityAt(Opacity * 0.85))

    # Comparsa 0,3 s (ingrandimento + dissolvenza), sosta 2,5 s, dissolvenza in uscita 0,6 s.
    FlashLevelUp<public>(Level:int)<suspends>:void =
        set BannerToken += 1
        MyToken := BannerToken
        LevelUpBanner.SetText(HudLevelUpText(GetReputationLevelName(Level)))
        SetBannerLook(0.4, 0.0)
        LevelUpBanner.SetVisibility(widget_visibility.Visible)
        var T:float = 0.0
        for (Index := 1..9):
            Sleep(FrameTime)
            if (BannerToken <> MyToken):
                return
            set T += 1.0 / 9.0
            SetBannerLook(PopScale(T), T)
        SetBannerLook(1.0, 1.0)
        Sleep(2.5)
        if (BannerToken <> MyToken):
            return
        set T = 0.0
        for (Index := 1..18):
            Sleep(FrameTime)
            if (BannerToken <> MyToken):
                return
            set T += 1.0 / 18.0
            SetBannerLook(1.0 + 0.1 * T, 1.0 - T)
        if (BannerToken = MyToken):
            LevelUpBanner.SetVisibility(widget_visibility.Collapsed)
