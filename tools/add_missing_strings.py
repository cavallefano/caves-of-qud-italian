"""
Add all missing strings to Strings.it.xml with Italian translations.
Follows CLAUDE.md: no pluralize in IT values, no gender agreement, verb-based structures.
"""
from pathlib import Path
from lxml import etree
import copy

ROOT = Path(__file__).resolve().parent.parent
EN_PATH = ROOT / "ExampleLanguage/Strings.example.xml"
IT_PATH = ROOT / "ItalianLanguage/languages/Strings.it.xml"

# ─── Translation dictionary ────────────────────────────────────────────────────
# Key: (ID, Context)  Value: Italian text (with ▶ prefix if needed by the code)
# For strings without specific context, use ("ID_text", "") as key.
# Special handling: if value starts with "▶" it's the full text,
# otherwise it's the translated ▶-less text (▶ added automatically).
#
# CLAUDE.md rules applied:
# - No |pluralize= in Italian values
# - Replace =x.pluralize:word= with fixed Italian plural
# - No gender agreement
# - Verb-based, impersonal structures preferred

TRANSLATIONS = {

    # ── AbilityManagerScreen ──────────────────────────────────────────────────
    ("Sort: =modes.textSelector#selected=", "AbilityManagerScreen sort mode setting"):
        "▶Ordina: =modes.textSelector#selected=",
    ("Search", "AbilityManagerScreen MenuOption Search"):
        "▶Cerca",
    ("Activate Selected Ability", "AbilityManagerScreen MenuOption ActivateSelectedAbility"):
        "▶Attiva Abilità Selezionata",
    ("Custom", "AbilityManagerScreen sort name Custom"):
        "▶Personalizzato",
    ("By Class", "AbilityManagerScreen sort name By Class"):
        "▶Per Classe",
    ("You have no activated abilities.", "AbilityManagerScreen no activated abilities"):
        "▶Non hai abilità attivate.",
    ("Choose Sort Mode", "AbilityManagerScreen choose sort mode"):
        "▶Scegli Modalità Ordinamento",
    ("Search text:", "AbilityManagerScreen SearchText Prompt"):
        "▶Testo ricerca:",
    ("No activated abilities found for '=searchtext='.", "AbilityManagerScreen NoAbilitiesMatchSeach"):
        "▶Nessuna abilità attivata trovata per '=searchtext='.",
    ("Search: =searchtext.color:w=", "AbilityManagerScreen MenuOption Search w/ Text"):
        "▶Cerca: =searchtext.color:w=",
    ("{{y|Type: }}=class=", "AbilityManagerScreen Type: ClassDisplayName"):
        "▶{{y|Tipo: }}=class=",
    ("{{C|Cooldown Remaining Turns: }}=turns=", "AbilityManagerScreen Cooldown Remaining Turns"):
        "▶{{C|Turni cooldown rimanenti: }}=turns=",
    ("Press the keyboard key to bind to =ability|color:w=}}", "AbilityManagerScreen HandleRebind PressTheKeyToBind"):
        "▶Premi il tasto da assegnare a =ability|color:w=}}",
    ("=thingy= is already bound to the system menu.", "AbilityManagerScreen HandleRebind AlreadySystemMenu"):
        "▶=thingy= è già assegnato al menu di sistema.",
    ("=thingy= is already bound to the ability picker.", "AbilityManagerScreen HandleRebind AlreadyAbilityPicker"):
        "▶=thingy= è già assegnato al selettore abilità.",
    ("Are you sure you wish to remove the binding for =somethingelse=?", "AbilityManagerScreen HandleRemoveBindAsync AreYouSure"):
        "▶Sei sicuro di voler rimuovere l'assegnazione per =somethingelse=?",

    # ── HighScoresScreen ──────────────────────────────────────────────────────
    ("Achievements", "HighScoresScreen MenuOption Achievements"):
        "▶Obiettivi",
    ("Ended Runs", "HighScoresScreen MenuOption EndedRuns"):
        "▶Partite Concluse",
    ("Daily (global)", "HighScoresScreen MenuOption Global(Daily)"):
        "▶Giornaliero (globale)",
    ("Daily (friends", "HighScoresScreen MenuOption Friends(daily)"):
        "▶Giornaliero (amici",
    ("Previous Day", "HighScoresScreen MenuOption Previous Day"):
        "▶Giorno Precedente",
    ("Next Day", "HighScoresScreen MenuOption NextDay"):
        "▶Giorno Successivo",
    ("{{W|ACHIEVEMENTS}}", "HighScoresScreen Achievements Title"):
        "▶{{W|OBIETTIVI}}",
    ("{{W|ENDED RUNS}}", "HighScoresScreen Ended Runs Title"):
        "▶{{W|PARTITE CONCLUSE}}",
    ("Fetching leaderboard", "HighScoresScreen Fetching Leaderboard"):
        "▶Caricamento classifica",
    ("=leaderboard|upper= =friendsOnly.if:(friends only)=", ""):
        "▶=leaderboard|upper= =friendsOnly.if:(solo amici)=",
    ("{{R|The game is currently running offline.}}", "HighScoresScreen FetchLeaderboard GameRunningOffline"):
        "▶{{R|Il gioco è attualmente offline.}}",
    ("An error has occurred, would you like to try again?", "HighScoresScreen FetchLeaderboard ErrorRetry"):
        "▶Si è verificato un errore. Riprovare?",
    ("Empty leaderboard", "HighScoresScreen FetchLeaderboard Empty Leaderboard"):
        "▶Classifica vuota",
    ("{{R|An error has occurred.}}", "HighScoresScreen FetchLeaderboard ErrorOccurred"):
        "▶{{R|Si è verificato un errore.}}",
    ("An error has occurred, would you like to try again?", "HighScoresScreen FetchLoaderboard ErrorTryAgain"):
        "▶Si è verificato un errore. Riprovare?",
    ("Are you sure you want to delete this?\n\n=highscore=", "HighScoresScreen HandleDelete AreYouSure"):
        "▶Sei sicuro di voler eliminare questo?\n\n=highscore=",

    # ── KeybindsScreen ────────────────────────────────────────────────────────
    ("{{K|None}}", "KeybindRow No Binds"):
        "▶{{K|Nessuno}}",
    ("{{C|=expand.expanded=}}", "KeybindRow Category Collapser"):
        "▶{{C|=expand.expanded=}}",
    ("Would you like to save your changes?", "KeybindsScreen Exit SaveYourChanges"):
        "▶Vuoi salvare le modifiche?",
    ("Are you sure you want to override your bindings with the default?", "KeybindsScreen HandleMenuOption OverwriteYourBindingsWithDefault"):
        "▶Sei sicuro di voler ripristinare i tasti predefiniti?",
    ("Can not remove the last binding for =command|color:C=.", "KeybindsScreen HandleMenuOption CannotRemoveLastBinding"):
        "▶Non puoi rimuovere l'ultimo tasto assegnato a =command|color:C=.",
    ("Are you sure you want to clear the binding for =description|color:C=?", "KeybindsScreen ConfirmClearTheBinding"):
        "▶Sei sicuro di voler cancellare il tasto per =description|color:C=?",
    ("Remove Keybind", "KeybindsScreen RemoveBind MenuOption"):
        "▶Rimuovi Tasto",
    ("Restore Defaults", "KeybindsScreen Restore Defaults"):
        "▶Ripristina Predefiniti",
    ("Keyboard && Mouse", "KeybindsScreen InputDevice Keyboard"):
        "▶Tastiera && Mouse",
    ("Gamepad", "KeybindsScreen InputDevice Gamepad"):
        "▶Gamepad",
    ("Select Controller", "KeybindsScreen Select Controller"):
        "▶Seleziona Controller",
    ("=description|color:W= is already bound to =conflicting.andList=.\n\nDo you want to bind it to =newcommand|color:C= instead?", "KeybindsScreen ConfirmConflictBind"):
        "▶=description|color:W= è già assegnato a =conflicting.andList=.\n\nVuoi assegnarlo a =newcommand|color:C= invece?",
    ("=description|color:W= is already bound to =conflicting.andList=.\n\nDo you want to bind it to =newcommand|color:C= anyway?", "KeybindsScreen ConfirmDynamicConflictBind"):
        "▶=description|color:W= è già assegnato a =conflicting.andList=.\n\nVuoi assegnarlo comunque a =newcommand|color:C=?",

    # ── ModManagerUI ──────────────────────────────────────────────────────────
    ("by =author=", "ModManagerUI ByAuthor"):
        "▶di =author=",
    ("{{W|[=commandKey:Accept]}} {{y|Press Button}}", "ModManagerUI Update PressButtonGamepad"):
        "▶{{W|[=commandKey:Accept]}} {{y|Premi Pulsante}}",
    ("{{W|[space]}} {{y|Press Button}}", "ModManagerUI Update PressButton"):
        "▶{{W|[spazio]}} {{y|Premi Pulsante}}",
    ("Your mod configuration has changed, do you want to apply your changes and restart the game?", "ModManagerUI OnCancel ApplyAndRestart"):
        "▶La configurazione mod è cambiata. Applicare le modifiche e riavviare il gioco?",

    # ── ModMenuLine ───────────────────────────────────────────────────────────
    ("by =author=", "ModMenuLine ByAuthor"):
        "▶di =author=",
    ("=bytes.bytes=", "ModMenuLine Byte Size"):
        "▶=bytes.bytes=",
    ("{{yellow|MISSING DEPENDENCY}}", "ModMenuLine MissingDependency"):
        "▶{{yellow|DIPENDENZA MANCANTE}}",
    ("{{green|ENABLED}}", "ModMenuLine Enabled"):
        "▶{{green|ATTIVA}}",
    ("{{black|DISABLED}}", "ModMenuLine Disabled"):
        "▶{{black|DISATTIVA}}",
    ("{{red|FAILED}}", "ModMenuLine Failed"):
        "▶{{red|ERRORE}}",
    ("{{W|# UPDATE AVAILABLE}}", "ModMenuLine UpdateAvailable"):
        "▶{{W|# AGGIORNAMENTO DISPONIBILE}}",
    ("{{w|# SCRIPTING}}", "ModMenuLine Scripting"):
        "▶{{w|# SCRIPTING}}",
    ("{{W|# HARMONY PATCHES}}", "ModMenuLine HarmonyPatches"):
        "▶{{W|# HARMONY PATCHES}}",

    # ── ModScrollerOne ────────────────────────────────────────────────────────
    ("=modname= contains scripts and has been permanently disabled in the options.\n{{K|(=options[OptionAllowCSMods].path=)}}", "ModScrollerOne OnActivate ModScriptsDisabled"):
        "▶=modname= contiene script ed è stata disabilitata in modo permanente nelle opzioni.\n{{K|(=options[OptionAllowCSMods].path=)}}",

    # ── CommonUIStrings ───────────────────────────────────────────────────────
    ("Navigate", "CommonUIStrings MenuOption Navigate"):
        "▶Naviga",
    ("Select", "CommonUIStrings MenuOption Select"):
        "▶Seleziona",
    ("Quit", "CommonUIStrings MenuOption Quit"):
        "▶Esci",
    ("Filter", "CommonUIStrings MenuOption Filter"):
        "▶Filtra",
    ("Collapse", "CommonUIStrings MenuOption Collapse"):
        "▶Comprimi",
    ("Expand", "CommonUIStrings MenuOption Expand"):
        "▶Espandi",
    ("Collapse All", "CommonUIStrings MenuOption CollapseAll"):
        "▶Comprimi Tutto",
    ("Expand All", "CommonUIStrings MenuOption ExpandAll"):
        "▶Espandi Tutto",
    ("Toggle Visibility", "CommonUIStrings MenuOption ToggleVisibility"):
        "▶Alterna Visibilità",
    ("Close Menu", "CommonUIStrings MenuOption CloseMenu"):
        "▶Chiudi Menu",
    ("Toggle Sort", "CommonUIStrings MenuOption ToggleSort"):
        "▶Alterna Ordinamento",
    ("Delete", "CommonUIStrings MenuOption Delete"):
        "▶Elimina",

    # ── TradeUI / XRLUITradeUI ────────────────────────────────────────────────
    ("=subject.Does:have|strip= nothing to trade.", "XRLUITradeUI nothing to trade popup"):
        "▶=subject.Does:have|strip= nulla da scambiare.",
    ("[ =subject.the.name's:withTitles|color:W= inventory ]", "TradeUI Name of target inventory - Trader's Inventory"):
        "▶[ inventario di =subject.the.name's:withTitles|color:W= ]",
    ("[ =subject.shortname|color:W= ]", "TradeUI Name of target inventory - non-living container etc"):
        "▶[ =subject.shortname|color:W= ]",
    ("=number=", "TradeUI ConsoleUI number selected (gets a color code added to it)"):
        "▶=number=",
    ("{{=color=|$}}{{C|=price=}}", "TradeUI ConsoleUI SelectedItemInfo LeftPrice"):
        "▶{{=color=|$}}{{C|=price=}}",
    ("{{K|=weight=#}} {{=color=|$}}{{C|=price=}}", "TradeUI ConsoleUI SelectedItemInfo Weight and Price"):
        "▶{{K|=weight=#}} {{=color=|$}}{{C|=price=}}",
    ("=weight=#", "TradeUI ConsoleUI WeightOnly"):
        "▶=weight=#",
    ("{{color|$}}{{c|=price=}}", "TradeUI ConsoleUI SelectedItemInfo RightPrice"):
        "▶{{color|$}}{{c|=price=}}",
    ("[{{y|=category=}}]", "TradeUI ConsoleUI CategoryName"):
        "▶[{{y|=category=}}]",
    ("{{=color=|$}}{{C|=price=}}", "TradeUI ConsoleUI SelectedItemInfo RightPrice"):
        "▶{{=color=|$}}{{C|=price=}}",
    ("[{{W|0-9}} Pick]", "TradeUI ConsoleUI 0-9 Pick"):
        "▶[{{W|0-9}} Scegli]",
    # New trade strings (different IDs from existing ones)
    ("=trader.T= will not trade with you until you pay =trader.them= the {{C|=owed=}} =owed.pluralize:dram= of {{B|fresh water}} you owe =trader.them=. Do you want to give =trader.them= your {{C|=available=}} =available.pluralize:dram= now?",
     "XRLUITradeUI WillNot Until Pay Some"):
        "▶=trader.T= non commercerà con te finché non paghi {{C|=owed=}} sorsi di {{B|acqua fresca}}. Vuoi dare a =trader.them= i tuoi {{C|=available=}} sorsi adesso?",
    ("You pony up =available= =available.pluralize:dram= of fresh water, and now owe =trader.the.name|strip= =owe= =owe.pluralize:dram=.",
     "XRLUITradeUI Pony Up Owe"):
        "▶Paghi =available= sorsi di acqua fresca, e ora devi =owe= sorsi a =trader.the.name|strip=.",

    # ── Look ──────────────────────────────────────────────────────────────────
    ("Look [{{C|=num=}}/{{C|=count=}}] |", "Look ShowLooker LookNum"):
        "▶Guarda [{{C|=num=}}/{{C|=count=}}] |",
    ("Look |", "Look ShowLooker Look1"):
        "▶Guarda |",
    ("=commandKey:Cancel= | (=commandKey:CmdLockUnlock=) {{W|U}}nlock", "Look ShowLooker Unlock"):
        "▶=commandKey:Cancel= | (=commandKey:CmdLockUnlock=) {{W|S}}blocca",
    ("=commandKey:Cancel= | (=commandKey:CmdLockUnlock=) {{W|L}}ock", "Look ShowLooker Lock"):
        "▶=commandKey:Cancel= | (=commandKey:CmdLockUnlock=) {{W|B}}locca",
    ("| =commandKey:V Positive=/=commandKey:V Negative= Change Selection", "Look ShowLooker ChangeSelection"):
        "▶| =commandKey:V Positive=/=commandKey:V Negative= Cambia Selezione",
    ("| =commandKey:Accept= Interact", "Look ShowLooker Interact"):
        "▶| =commandKey:Accept= Interagisci",
    ("| =commandKey:CmdWalk= Walk", "Look ShowLooker Walk"):
        "▶| =commandKey:CmdWalk= Cammina",
    ("| {{hotkey|n}} Show NavWeight", "Look ShowLooker ShowNavWeight(Debug)"):
        "▶| {{hotkey|n}} Mostra NavWeight",
    ("<MORE - use {{W|PgUp}} to scroll up>", "Look ShowLooker ConsoleUI MoreScrollUp"):
        "▶<PIÙ - usa {{W|PgSu}} per scorrere su>",
    ("<MORE - use {{W|PgDown}} to scroll down>", "Look ShowLooker ConsoleUI MoreScrollDown"):
        "▶<PIÙ - usa {{W|PgGiù}} per scorrere giù>",

    # ── PickTarget ────────────────────────────────────────────────────────────
    ("=label|addPipe= [Select a direction]", "UI.PickDirection modern title"):
        "▶=label|addPipe= [Seleziona direzione]",
    ("=label|addPipe= [Select a direction]", "UI.PickDirection classic title"):
        "▶=label|addPipe= [Seleziona direzione]",
    ("{{K|[Space]/[5]}} Start =what= - =number= =number.pluralize:square= left - {{W|Escape}}-Cancel",
     "PickTarget Pick Line Top Bar Cant Start"):
        "▶{{K|[Spazio]/[5]}} Inizia =what= - =number= caselle rimaste - {{W|Escape}}-Annulla",
    ("{{W|[Space]/[5]}} Start =what= - =number|color:C= =number.pluralize:square= left - {{W|Escape}}-Cancel",
     "PickTarget Pick Line Top Bar Can Start"):
        "▶{{W|[Spazio]/[5]}} Inizia =what= - =number|color:C= caselle rimaste - {{W|Escape}}-Annulla",
    ("{{W|[Space]/[5]}} End =what= - =number|color:C= =number.pluralize:square= left - {{W|Escape}}-Clear",
     "PickTarget Pick Line Top Bar Started"):
        "▶{{W|[Spazio]/[5]}} Termina =what= - =number|color:C= caselle rimaste - {{W|Escape}}-Cancella",
    ("=commandKey:Accept=-Select", "PickTarget ShowPicker Control Bar SelectButton"):
        "▶=commandKey:Accept=-Seleziona",
    ("Unlock (=commandKey:CmdLockUnlock=))", "PickTarget ShowPicker Control Bar UnlockButton"):
        "▶Sblocca (=commandKey:CmdLockUnlock=))",
    ("=commandKeyConsole:Accept-Select", "PickTarget ConsoleUI Select"):
        "▶=commandKeyConsole:Accept-Seleziona",
    ("=locked.if:Unlock:Lock= (=commandKeyConsole:CmdLockUnlock=)", "PickTarget ConsoleUI Lock"):
        "▶=locked.if:Sblocca:Blocca= (=commandKeyConsole:CmdLockUnlock=)",

    # ── UI.Books ──────────────────────────────────────────────────────────────
    (" [=navLeft=]-Previous Page [=navRight=]-Next Page [=commandKey:Cancel=]-Exit ", "UI.Books nav shortcuts"):
        "▶ [=navLeft=]-Pagina Prec. [=navRight=]-Pagina Succ. [=commandKey:Cancel=]-Esci",
    ("[ {{Y|=title=}} ]", "UI.Books static book title"):
        "▶[ {{Y|=title=}} ]",
    ("[ Page {{C|=page=}} of {{C|=pagecount=}} ]", "UI.Books static book page"):
        "▶[ Pagina {{C|=page=}} di {{C|=pagecount=}} ]",
    ("[ {{Y|=title=}} ]", "UI.Books dynamic book title"):
        "▶[ {{Y|=title=}} ]",
    ("[ Page {{C|=page=}} of {{C|=pagecount=}} ]", "UI.Books dynamic book page"):
        "▶[ Pagina {{C|=page=}} di {{C|=pagecount=}} ]",

    # ── Options ───────────────────────────────────────────────────────────────
    (" -> ", "Options Path Delegate Arrow"):
        "▶ -> ",
    ("Options", "Options Path Delegate Start"):
        "▶Opzioni",
    ("=expand.expanded=", "OptionsCategoryControl category expanded"):
        "▶=expand.expanded=",
    ("Toggle Option", "OptionsCheckboxControl Toggle Option"):
        "▶Alterna Opzione",
    ("{{=checkcolor=|=checked.checkbox.basic=}} {{W|=title=}}", "OptionsCheckboxControl checkbox control wasSelectedTrue"):
        "▶{{=checkcolor=|=checked.checkbox.basic=}} {{W|=title=}}",
    ("=checked.checkbox.basic= =title=", "OptionsCheckboxControl checkbox control wasSelectedFalse"):
        "▶=checked.checkbox.basic= =title=",
    ("Option: =selectedoptiontitlefield=", "OptionsScreen PopupTitle"):
        "▶Opzione: =selectedoptiontitlefield=",
    ("Help", "OptionsScreen Help"):
        "▶Aiuto",
    ("Change Value", "OptionsSliderControl Change Value"):
        "▶Modifica Valore",
    ("Change Value", "OptionsSliderControl Arrows Change Value"):
        "▶Modifica Valore",
    ("Save", "OptionsSliderControl Save Value"):
        "▶Salva",
    ("Cancel", "OptionsSliderControl Cancel Value"):
        "▶Annulla",

    # ── PickGameObjectScreen ──────────────────────────────────────────────────
    ("A-Z", "PickGameObjectScreen SortMode az"):
        "▶A-Z",
    ("By Class", "PickGameObjectScreen SortMode category"):
        "▶Per Classe",
    ("Take All", "PickGameObjectScreen TakeAll Desc"):
        "▶Prendi Tutto",
    ("Store an Item", "PickGameObjectScreen StoreItems Desc"):
        "▶Riponi Oggetto",

    # ── CharacterMutationLine / CharacterStatusScreen ─────────────────────────
    ("{{y|=mutation.name:withAnnotations=}}", "CharacterMutationLine mutation no level"):
        "▶{{y|=mutation.name:withAnnotations=}}",
    ("{{y|=mutation.name:withAnnotations= ({{=levelcolor=|=mutation.level=}})}}", "CharacterMutationLine mutation with level"):
        "▶{{y|=mutation.name:withAnnotations= ({{=levelcolor=|=mutation.level=}})}}",
    ("Level: =level= » HP: =hp=/=hpfull= » XP: =xp=/=xpnextlevel= » Weight: =weight=#", "CharacterStatusScreen stats line level hp xp weight"):
        "▶Livello: =level= » PV: =hp=/=hpfull= » PE: =xp=/=xpnextlevel= » Peso: =weight=#",
    ("Buy =subject.MutationTerm=", "CharacterStatusScreen Buy Mutation description"):
        "▶Acquista =subject.MutationTerm=",

    # ── FactionStatusScreen ───────────────────────────────────────────────────
    ("Highest Reputation", "FactionStatusScreen sort mode name highrep"):
        "▶Reputazione Massima",
    ("Lowest Reputation", "FactionStatusScreen sort mode name lowrep"):
        "▶Reputazione Minima",

    # ── Tinkering ─────────────────────────────────────────────────────────────
    ("< =commandKeyConsole:Page Left|color:W= Journal | Skills =commandKeyConsole:Page Right|color:W= >", "Tinkering ConsoleUI ScrollText"):
        "▶< =commandKeyConsole:Page Left|color:W= Diario | Abilità =commandKeyConsole:Page Right|color:W= >",
    ("[ {{W|Tinkering}} ]", "Tinkering ConsoleUI Header"):
        "▶[ {{W|Artigianato}} ]",
    ("{{R|hostiles nearby}}", "Tinkering ConsoleUI HostilesNearby"):
        "▶{{R|nemici nelle vicinanze}}",
    ("{{Y|>}} {{W|Build}}    {{w|Mod}}", "Tinkering ConsoleUI Build/Mod picker BuildSelected"):
        "▶{{Y|>}} {{W|Costruisci}}    {{w|Mod}}",
    ("{{w|Build}}  {{Y|>}} {{W|Mod}}", "Tinkering ConsoleUI Build/Mod picker ModSelected"):
        "▶{{w|Costruisci}}  {{Y|>}} {{W|Mod}}",
    ("You don't have the Tinkering skill.", "Tinkering ConsoleUI DontHaveSkill"):
        "▶Non hai l'abilità Artigianato.",
    ("You don't have any modification schematics.", "Tinkering ConsoleUI NoModSchematics"):
        "▶Non hai schemi di modifica.",
    ("You don't have any moddable items.", "Tinkering ConsoleUI NoModdableItems"):
        "▶Non hai oggetti modificabili.",
    ("=modname= <=cost=>", "Tinkering ConsoleUI Mod and Cost"):
        "▶=modname= <=cost=>",
    ("=commandKeyConsole:Accept= Mod Item  =commandKeyConsole:CmdInsert= List Mods  =commandKeyConsole:Cancel= Exit",
     "Tinkering ConsoleUI ListOfCommandsAndKeybinds"):
        "▶=commandKeyConsole:Accept= Modifica  =commandKeyConsole:CmdInsert= Lista Mod  =commandKeyConsole:Cancel= Esci",
    ("You don't have any item schematics.", "Tinkering ConsoleUI NoItemSchematics"):
        "▶Non hai schemi di oggetti.",
    ("=commandKeyConsole:Accept= Build  =commandKeyConsole:V Positive=/=commandKeyConsole:V Negative= Scroll  =commandKeyConsole:Cancel= Exit",
     "Tinkering ConsoleUI Keybinds & Commands line"):
        "▶=commandKeyConsole:Accept= Costruisci  =commandKeyConsole:V Positive=/=commandKeyConsole:V Negative= Scorri  =commandKeyConsole:Cancel= Esci",
    ("Bit Locker", "Tinkering ConsoleUI Bit Locker"):
        "▶Bit Locker",
    ("=have.magnitude=", ""):
        "▶=have.magnitude=",
    ("=bit= =description=", "Tinkering ConsoleUI Bitcost"):
        "▶=bit= =description=",
    ("-or-", "Tinkering ConsoleUI -or-"):
        "▶-o-",
    ("You can't craft with that =subject=.", "Tinkering FakeIngredient"):
        "▶Non puoi costruire con =subject=.",
    ("You don't have the required ingredient: =ingredients.orList=!", "Tinkering MissingIngredient"):
        "▶Non hai l'ingrediente richiesto: =ingredients.orList=!",
    ("You can't tinker with hostiles nearby!", "Tinkering CantTinkerWithHostiles"):
        "▶Non puoi artigianare con nemici nelle vicinanze!",
    ("You can't unequip =subject.the.name=.", "Tinkering Can'tUnequip"):
        "▶Non puoi rimuovere =subject.the.name=.",
    ("You cannot use the ingredient!", "Tinkering Can'tUseTheIngredient"):
        "▶Non puoi usare questo ingrediente!",
    ("=item.the.name|strip=", "Tinkering Snapshot =oldname="):
        "▶=item.the.name|strip=",
    ("You mod =oldname= to be =modtype|color:C=.", "Tinkering YouModXToBeY"):
        "▶Modifichi =oldname= in =modtype|color:C=.",
    ("=subject.Does:seem= to have taken on new qualities.", "Tinkering TookOnNewQualities"):
        "▶=subject.Does:seem= assumere nuove qualità.",
    ("You don't have the required skill: =skill=!", "Tinkering Don'tHaveRequiredSkill"):
        "▶Non hai l'abilità richiesta: =skill=!",
    ("You tinker up =num.a.or.x.things#object=!", "Tinkering YouTinkerUp"):
        "▶Costruisci =num.a.or.x.things#object=!",
    ("{{K|You don't have any schematics.}}", "TinkeringLine NoSchematics"):
        "▶{{K|Non hai schemi.}}",
    ("Choose a schematic.", "Tinkering ChooseSchematic"):
        "▶Scegli uno schema.",
    ("You have a flash of insight and scribe =object.a.name:long=.", "Tinkering Learn FlashOfInsight"):
        "▶Hai un lampo d'intuizione e scrivi =object.a.name:long=.",

    # ── DataDisk ──────────────────────────────────────────────────────────────
    ("You don't have the required <=bitcost=> bits! You have:\n\n=bits=", "DataDisk InventoryActionEvent MissingRequiredBits"):
        "▶Non hai i bit richiesti <=bitcost=>! Hai:\n\n=bits=",
    (": {{C|=resultingitem=}} <=bitcost=>", "DataDisk GetDisplayNameEvent Item"):
        "▶: {{C|=resultingitem=}} <=bitcost=>",
    (": [{{W|Item mod}}] - {{C|=modname=}}", "DataDisk GetDisplayNameEvent Mod"):
        "▶: [{{W|Mod oggetto}}] - {{C|=modname=}}",
    ("Adds item modification: =moddescription=", "DataDisk GetShortDescriptionEvent Mod"):
        "▶Aggiunge modifica: =moddescription=",
    ("{{rules|Creates:}} =num.cardinal= =subject.pluralName=", "DataDisk GetShortDescriptionEvent Batch"):
        "▶{{rules|Crea:}} =num.cardinal= =subject.pluralName=",
    ("{{rules|Creates:}} =subject.displayNameOnlyDirect=", "DataDisk GetShortDescriptionEvent Batch"):
        "▶{{rules|Crea:}} =subject.displayNameOnlyDirect=",
    ("You already know that recipe!", "DataDisk InventoryActionEvent AlreadyKnow"):
        "▶Conosci già questa ricetta!",
    ("You don't have the required skill: =skill=!", "DataDisk InventoryActionEvent MissingSkill"):
        "▶Non hai l'abilità richiesta: =skill=!",
    ("You learn the item modification {{W|=modname=}}.", "DataDisk InventoryActionEvent YouLearnMod"):
        "▶Impari la modifica {{W|=modname=}}.",
    ("You learn to build =subject.pluralName=.", "DataDisk InventoryActionEvent YouLearnItem"):
        "▶Impari a costruire =subject.pluralName=.",
    ("You can't tinker with hostiles nearby!", "DataDisk InventoryActionsEvent HostilesNearby"):
        "▶Non puoi artigianare con nemici nelle vicinanze!",
    ("=subject.name=", "DataDisk InventoryActionsEvent Tinker =ingredientList= item name"):
        "▶=subject.name=",
    ("You don't have the required ingredient: =ingredientList.orlist=", "DataDisk InventoryActionsEvent MissingIngredientList"):
        "▶Non hai l'ingrediente richiesto: =ingredientList.orlist=",
    ("You cannot use the ingredient!", "DataDisk InventoryActionsEvent CannotUseIngredient"):
        "▶Non puoi usare questo ingrediente!",
    ("=subject.Does:tinker= up =number.a.or.cardinal.names#object=!", "DataDisk You tinker up..."):
        "▶=subject.Does:tinker= =number.a.or.cardinal.names#object=!",

    # ── Stomach / Water status ────────────────────────────────────────────────
    ("{{g|Sated}}", "Stomach Sated"):
        "▶{{g|Sazio}}",
    ("{{W|Hungry}}", "Stomach Hungry"):
        "▶{{W|Affamato}}",
    ("{{R|Wilted!}}", "Stomach Wilted"):
        "▶{{R|Avvizzito!}}",
    ("{{R|Famished!}}", "Stomach Famished"):
        "▶{{R|Affamato!}}",
    ("{{R|Desiccated!}}", "Stomach Water Amphibious Desiccated"):
        "▶{{R|Disseccato!}}",
    ("{{r|Dry}}", "Stomach Water Amphibious Dry"):
        "▶{{r|Secco}}",
    ("{{c|Moist}}", "Stomach Water Amphibious Moist"):
        "▶{{c|Umido}}",
    ("{{b|Wet}}", "Stomach Water Amphibious Wet"):
        "▶{{b|Bagnato}}",
    ("{{B|Soaked}}", "Stomach Water Amphibious Soaked"):
        "▶{{B|Inzuppato}}",
    ("{{R|Dehydrated!}}", "Stomach Water Dehydrated"):
        "▶{{R|Disidratato!}}",
    ("{{r|Parched}}", "Stomach Water Parched"):
        "▶{{r|Assetato}}",
    ("{{Y|Thirsty}}", "Stomach Water Thirsty"):
        "▶{{Y|Assetato}}",
    ("{{g|Quenched}}", "Stomach Water Quenched"):
        "▶{{g|Dissetato}}",
    ("{{G|Tumescent}}", "Stomach Water Tumescent"):
        "▶{{G|Rigonfio}}",
    ("You vomit!", "Stomach Vomit"):
        "▶Vomiti!",
    ("=subject.Does:vomit= everywhere!", "Stomach Vomit Everywhere"):
        "▶=subject.Does:vomit= dappertutto!",
    ("desiccated", "Stomach Amphibious Minus Water"):
        "▶disseccato",
    ("dehydrated", "Stomach Not Amphibious Minus Water"):
        "▶disidratato",
    ("=subject.Does:pour= fresh water over =subject.itself=.", "Stomach pour over message no source"):
        "▶=subject.Does:pour= acqua fresca su =subject.itself=.",
    ("=subject.Does:pour= fresh water from =object.the.name:itsPossessor= over =subject.itself=.", "Stomach pour over message with source"):
        "▶=subject.Does:pour= acqua fresca da =object.the.name:itsPossessor= su =subject.itself=.",
    ("=subject.Does:take= a sip of fresh water.", "Stomach sip message no source"):
        "▶=subject.Does:take= un sorso di acqua fresca.",
    ("=subject.Does:take= a sip of fresh water from =object.the.name:itsPossessor=.", "Stomach sip message with source"):
        "▶=subject.Does:take= un sorso di acqua fresca da =object.the.name:itsPossessor=.",
    ("You have run out of {{B|water}}! Do you want to stop travelling?", "Stomach runoutofwater question"):
        "▶Hai esaurito l'{{B|acqua}}! Vuoi smettere di viaggiare?",
    ("You are taking =damage= damage from dehydration.", "Stomach dehydration damage message"):
        "▶Subisci =damage= danni per disidratazione.",
    ("You are taking =damage= damage from desiccation.", "Stomach desiccation damage message"):
        "▶Subisci =damage= danni per disseccamento.",
    ("You are healed for =amount= by the heat.", "HeatAbsorbtion heal message (player only)"):
        "▶Vieni curato di =amount= dal calore.",
    ("You can't bask with hostiles nearby.", "Photosyntheic Skin Bask Error"):
        "▶Non puoi scaldarti al sole con nemici nelle vicinanze.",

    # ── CookingDomain ─────────────────────────────────────────────────────────
    ("=bonus.signed= Acid Resistance", "CookingDomainAcid_UnitResist Description - Amount known"):
        "▶=bonus.signed= Resistenza agli Acidi",
    ("+10-15 Acid Resistance", "CookingDomainAcid_UnitResist Description"):
        "▶+10-15 Resistenza agli Acidi",
    ("=subject.they= =subject.verb:gain= +8 Agility for 50 turns.", "CookingDomainAgility_LargeAgilityBuff_ProceduralCookingTriggeredAction Description"):
        "▶=subject.they= =subject.verb:gain= +8 Agilità per 50 turni.",
    ("=subject.does:assume= a limber pose.", "CookingDomainAgility_LargeAgilityBuff_ProceduralCookingTriggeredAction Notification"):
        "▶=subject.does:assume= una postura agile.",
    ("=subject.they= shank =subject.their= opponent.", "CookingDomainAgility_Shank_ProceduralCookingTriggeredAction Description"):
        "▶=subject.they= colpisce l'avversario con precisione.",
    ("=subject.does:perform= an act of nimble violence.", "CookingDomainAgility_Shank_ProceduralCookingTriggeredAction Notification"):
        "▶=subject.does:perform= un atto di violenza agile.",
    ("whenever =subject.thisCreature= =subject.verb:perform= a critical hit,", "CookingDomainAgility_OnPerformCriticalHit Description"):
        "▶ogni volta che =subject.thisCreature= =subject.verb:perform= un colpo critico,",
    ("+4 Agility", "CookingDomainAgility_UnitAgility Description"):
        "▶+4 Agilità",
    ("=subject.they= =subject.verb:gain= +6 AV for 50 turns.", "CookingDomainArmor_LargeAVBuff_ProceduralCookingTriggeredAction Description"):
        "▶=subject.they= =subject.verb:gain= +6 AV per 50 turni.",
    ("=subject.does:stiffen=.", "CookingDomainArmor_LargeAVBuff_ProceduralCookingTriggeredAction Notification"):
        "▶=subject.does:stiffen=.",
    ("whenever =subject.thisCreature= =subject.verb:suffer= =tier|article=X or greater physical penetration,", "CookingDomainArmor_OnPenetration Description"):
        "▶ogni volta che =subject.thisCreature= =subject.verb:suffer= penetrazione fisica pari o superiore a =tier|article=X,",
    ("+2 AV", "CookingDomainArmor_UnitAV Description"):
        "▶+2 AV",
    ("=subject.they= identify all artifacts on the local map.", "CookingDomainArtifact_IdentifyAllInZone_ProceduralCookingTriggeredAction Description"):
        "▶=subject.they= identifica tutti gli artefatti sulla mappa locale.",
    ("=subject.Does:flush= with understanding of =object.a.name=.", "CookingDomainArtifact_IdentifyAllInZone_ProceduralCookingTriggeredAction Message log"):
        "▶=subject.Does:flush= di comprensione riguardo =object.a.name=.",
    ("whenever =subject.thisCreature= =subject.verb:identify= an artifact,", "CookingDomainArtifact_OnIdentify Description"):
        "▶ogni volta che =subject.thisCreature= =subject.verb:identify= un artefatto,",
    ("Nothing happened.", "CookingDomainAttributes_UnitPermanentAllStats_25Percent Description"):
        "▶Nulla è accaduto.",
    ("=bonus.signed= to all six attributes permanently", "CookingDomainAttributes_UnitPermanentAllStats_25Percent Description"):
        "▶=bonus.signed= a tutti e sei gli attributi in modo permanente",
    ("25% chance to gain +1 Strength, Agility, Toughness, Intelligence, Willpower, and Ego permanently.", "CookingDomainAttributes_UnitPermanentAllStats_25Percent Description - Unrolled"):
        "▶25% di probabilità di ottenere +1 a Forza, Agilità, Robustezza, Intelligenza, Volontà ed Ego in modo permanente.",
    ("You rejoiced in a drop of nectar.", "CookingDomainAttributes_UnitPermanentAllStats_25Percent Journal Accomplishment"):
        "▶Ti sei rallegrato per una goccia di nettare.",
    ("=name= the Eater supped on royal nectar and metamorphosed into Godhead.", "CookingDomainAttributes_UnitPermanentAllStats_25Percent Journal muralText"):
        "▶=name= il Mangiatore assaporò nettare regale e si metamorfosò nella Divinità.",
    ("While traveling through =terrain.t=, =name= stopped at a tavern near =landmark.nearest=. There =subject.they= wisely declined to play a game of dice and instead supped on a nourishing serving of Eaters' nectar.",
     "CookingDomainAttributes_UnitPermanentAllStats_25Percent Journal gospelText"):
        "▶Mentre viaggiava attraverso =terrain.t=, =name= si fermò in una taverna vicino a =landmark.nearest=. Lì =subject.they= rifiutò saggiamente di giocare a dadi e consumò invece una porzione nutriente di nettare dei Mangiatori.",
    ("=subject.they= don't thirst for the next 12 hours.", "NoThirst_ProceduralCookingTriggeredAction Description"):
        "▶=subject.they= non patisce la sete per le prossime 12 ore.",
    ("=subject.they= don't thirst.", "NoThirst_ProceduralCookingTriggeredAction_Effect Details"):
        "▶=subject.they= non patisce la sete.",
    ("whenever =subject.thisCreature= =subject.verb:drink= freshwater, there's a 25% chance", "OnDrinkWaterProceduralCookingTrigger Description"):
        "▶ogni volta che =subject.thisCreature= =subject.verb:drink= acqua dolce, c'è il 25% di probabilità che",
    ("=subject.thisCreature= =subject.verb:thirst= at half rate.", "ProceduralCookingEffectUnit_LessThirst Description"):
        "▶=subject.thisCreature= =subject.verb:thirst= a metà velocità.",
    ("You eat the meal. It's tastier than usual.", "BasicCookingEffect WellFedMessage"):
        "▶Mangi il pasto. È più gustoso del solito.",
    ("{{W|well fed}}", "BasicCookingEffect DisplayName"):
        "▶{{W|ben nutrito}}",
    ("You eat the meal. It's tastier than usual.", "BasicTriggeredCookingEffect WellFedMessage"):
        "▶Mangi il pasto. È più gustoso del solito.",
    ("{{W|well fed}}", "BasicTriggeredCookingEffect DisplayName"):
        "▶{{W|ben nutrito}}",
    ("{{w|metabolized effect}}", "BasicTriggeredCookingEffect Description"):
        "▶{{w|effetto metabolico}}",
    ("+10% to natural healing rate", "BasicCookingEffect_Regeneration Details"):
        "▶+10% alla velocità di guarigione naturale",
    ("+1 to hit", "BasicCookingEffect_ToHit Details"):
        "▶+1 ai tiri per colpire",
    ("=amount.signed= =stat.Name=", "BasicCookingEffect_RandomStat Details"):
        "▶=amount.signed= =stat.Name=",
    ("+10% hit points", "BasicCookingEffect_Hitpoints Details"):
        "▶+10% punti vita",
    ("=amount.signed= =amount.pluralize:hit point=", "BasicCookingEffect_Hitpoints Details Amount Known"):
        "▶=amount.signed= punti vita",
    ("+1 MA", "BasicCookingEffect_MA Details"):
        "▶+1 MA",
    ("+3% Quickness", "BasicCookingEffect_Quickness Details"):
        "▶+3% Rapidità",
    ("+6% Move Speed", "BasicCookingEffect_MS Details"):
        "▶+6% Velocità Movimento",
    ("+10-15 Cold Resistance", "CookingDomainCold_UnitResist Description"):
        "▶+10-15 Resistenza al Freddo",
    ("+10-15 Electric Resist", "CookingDomainElectric_ResistUnit Description - unknown rolls"):
        "▶+10-15 Resistenza Elettrica",
    ("+50-75 Electric Resist", "CookingDomainElectric_ExtraResistUnit Description - unknown rolls"):
        "▶+50-75 Resistenza Elettrica",
    ("+10-15 Heat Resistance", "CookingDomainHeat_UnitResist Description - Unknown roll"):
        "▶+10-15 Resistenza al Calore",
    ("+10-15% max HP", "CookingDomainHP_UnitHP Description - Unknown rolls"):
        "▶+10-15% PV massimi",
    ("+10-15% to natural healing rate", "CookingDomainRegenLowtier_RegenerationUnit Description - Unknown Rolls"):
        "▶+10-15% alla velocità di guarigione naturale",
    ("+100 reputation with flowers, roots, succulents, trees, vines, and the Consortium of Phyta", "CookingDomainPlant_UnitPlantReputationLowTier Description"):
        "▶+100 reputazione con fiori, radici, succulente, alberi, viti e il Consorzio di Phyta",
    ("+100% to natural healing rate", "CookingDomainRegenHightier_RegenerationUnit - Description"):
        "▶+100% alla velocità di guarigione naturale",
    ("+13 + (Photosynthetic Skin level * 2) Quickness", "CookingDomainPhotosyntheticSkin_UnitQuickness Description - Unknown tier"):
        "▶+13 + (livello Pelle Fotosintetica × 2) Rapidità",
    ("+2 MA", "CookingDomainFear_UnitBonusMA Description"):
        "▶+2 MA",
    ("+20% + (Photosynthetic Skin level * 10)% to natural healing rate", "CookingDomainPhotosyntheticSkin_RegenerationUnit Description - Tier unknown"):
        "▶+20% + (livello Pelle Fotosintetica × 10)% alla velocità di guarigione naturale",
    ("+200 reputation with flowers, roots, succulents, trees, vines, and the Consortium of Phyta", "CookingDomainPlant_UnitPlantReputationHighTier Description"):
        "▶+200 reputazione con fiori, radici, succulente, alberi, viti e il Consorzio di Phyta",
    ("+3 to saves vs. disease", "CookingDomainMedicinal_DiseaseResistUnit Description"):
        "▶+3 ai tiri salvezza contro le malattie",
    ("+300 reputation with fungi", "CookingDomainFungus_FungusReputationUnit Description"):
        "▶+300 reputazione con i funghi",
    ("+4 DV", "CookingDomainDarkness_UnitDV Description"):
        "▶+4 DV",
    ("+4 Ego", "CookingDomainLove_UnitEgo Description"):
        "▶+4 Ego",
    ("+4 Strength", "CookingDomainStrength_UnitStrength Description"):
        "▶+4 Forza",
    ("+4 Willpower", "CookingDomainWillpower_UnitWillpower Description"):
        "▶+4 Volontà",
    ("+4-5 Quickness", "CookingDomainQuickness_UnitQuickness Description - Unknown rolls"):
        "▶+4-5 Rapidità",
    ("+8-12 to saves vs. bleeding", "CookingDomainRegenLowtier_BleedResistUnit Description - Unknown rolls"):
        "▶+8-12 ai tiri salvezza contro le emorragie",
    ("+bleeding", "ModSpiked ShieldSlamDamage ExtraDesc (default)"):
        "▶+emorragia",
    ("+1 AV permanently", "CookingDomainDensity_UnitPermanentAV Description"):
        "▶+1 AV in modo permanente",
    ("+1 AV permanently. Small chance of gravitational collapse.", "CookingDomainDensity_UnitPermanentAV Description - Unknown roll"):
        "▶+1 AV in modo permanente. Piccola probabilità di collasso gravitazionale.",
    ("=bonus.signed= Electric Resistance", "CookingDomainElectric_ResistUnit Description"):
        "▶=bonus.signed= Resistenza Elettrica",
    ("=bonus.signed= Electric Resistance", "CookingDomainElectric_ExtraResistUnit Description"):
        "▶=bonus.signed= Resistenza Elettrica",
    ("=bonus.signed= Heat Resistance", "CookingDomainHeat_UnitResist Description"):
        "▶=bonus.signed= Resistenza al Calore",
    ("=subject.it.does:release= an electrical discharge per Electrical Generation at level =tier=.", "CookingDomainElectric_Discharge_ProceduralCookingTriggeredAction Description - known tier"):
        "▶=subject.it.does:release= una scarica elettrica per Generazione Elettrica al livello =tier=.",
    ("=subject.it.does:release= an electrical discharge per Electrical Generation at level 5-6.", "CookingDomainElectric_Discharge_ProceduralCookingTriggeredAction Description - unknown rolls"):
        "▶=subject.it.does:release= una scarica elettrica per Generazione Elettrica al livello 5-6.",
    ("=subject.does:release= a powerful electrical discharge.", "CookingDomainElectric_Discharge_ProceduralCookingTriggeredAction Notification"):
        "▶=subject.does:release= una potente scarica elettrica.",
    ("=subject.it.does:gain= 40-50 Electric Resist for 6 hours.", "CookingDomainElectric_SmallElectricResist_ProceduralCookingTriggeredAction Description"):
        "▶=subject.it.does:gain= 40-50 Resistenza Elettrica per 6 ore.",
    ("=subject.does:become= fortified against electrical damage.", "CookingDomainElectric_SmallElectricResist_ProceduralCookingTriggeredAction Notification"):
        "▶=subject.does:become= protetto contro i danni elettrici.",
    ("=subject.it.does:gain= 125-175 Electric Resist for 50 turns.", "CookingDomainElectric_LargeElectricResist_ProceduralCookingTriggeredAction Description"):
        "▶=subject.it.does:gain= 125-175 Resistenza Elettrica per 50 turni.",
    ("=subject.does:become= impervious to electrical damage.", "CookingDomainElectric_LargeElectricResist_ProceduralCookingTriggeredAction Notification"):
        "▶=subject.does:become= immune ai danni elettrici.",
    ("whenever =subject.thisCreature= =subject.verb:take= electric damage, there's a 50% chance", "CookingDomainElectric_OnElectricDamaged Description"):
        "▶ogni volta che =subject.thisCreature= =subject.verb:take= danno elettrico, c'è il 50% di probabilità che",
    ("whenever =subject.thisCreature= =subject.verb:deal= electric damage, there's a 25% chance", "CookingDomainElectric_OnDealingElectricDamage Description"):
        "▶ogni volta che =subject.thisCreature= =subject.verb:deal= danno elettrico, c'è il 25% di probabilità che",
    ("=subject.it.does:intimidate= creatures around =subject.them=.", "CookingDomainFear_Intimidate_ProceduralCookingTriggeredAction Description"):
        "▶=subject.it.does:intimidate= le creature intorno a =subject.them=.",
    ("=subject.does:intimidate= everyone around =subject.them=.", "CookingDomainFear_Intimidate_ProceduralCookingTriggeredAction Notification"):
        "▶=subject.does:intimidate= tutti intorno a =subject.them=.",
    ("=subject.it.does:become= immune to fear for 6 hours.", "CookingDomainFear_FearImmunity_ProceduralCookingTriggeredAction Description"):
        "▶=subject.it.does:become= immune alla paura per 6 ore.",
    ("=subject.does:become= immune to fear.", "CookingDomainFear_FearImmunity_ProceduralCookingTriggeredAction Notification"):
        "▶=subject.does:become= immune alla paura.",
    ("Immune to fear.", "CookingDomainFear_FearImmunity_ProceduralCookingTriggeredActionEffect Details"):
        "▶Immune alla paura.",
    ("whenever =subject.thisCreature= =subject.verb:become= afraid,", "CookingDomainFear_OnFeared Description"):
        "▶ogni volta che =subject.thisCreature= =subject.verb:become= impaurito,",
    ("whenever =subject.thisCreature= =subject.verb:eat= a dreadroot tuber or lah petal,", "CookingDomainFear_OnEatLah Description"):
        "▶ogni volta che =subject.thisCreature= =subject.verb:eat= un tubero di radice-del-terrore o un petalo di lah,",
    ("Can use =skillName=.", "CookingDomainFear_UnitIntimidate Description"):
        "▶Può usare =skillName=.",
    ("=bonus.signed= bonus on Ego roll when using Intimidate.", "CookingDomainFear_UnitIntimidate Description - Bonus"):
        "▶=bonus.signed= bonus al tiro Ego usando Intimidazione.",
    ("Can use =skillName=. If =subject.they= =subject.verb:already:have= =skillName=, gain a =bonus.signed= bonus on the Ego roll when using =skillName=.", "CookingDomainFear_UnitIntimidate Description - Roll unknown"):
        "▶Può usare =skillName=. Se =subject.they= =subject.verb:already:have= già =skillName=, ottieni =bonus.signed= al tiro Ego.",
    ("Can use =skillName=.", "CookingDomainFear_UnitIntimidate Description - Roll unknown"):
        "▶Può usare =skillName=.",
    ("=subject.it.does:emit= a ray of flame per Flaming Hands at level 5-6.", "CookingDomainHeat_FlamingHandsCharge_ProceduralCookingTriggeredAction Description"):
        "▶=subject.it.does:emit= un raggio di fiamme per Mani Fiammeggianti al livello 5-6.",
    ("=subject.does:emit= a powerful ray of flame.", "CookingDomainHeat_FlamingHandsCharge_ProceduralCookingTriggeredAction Notification"):
        "▶=subject.does:emit= un potente raggio di fiamme.",
    ("=subject.it.does:toast= an area per Pyrokinesis at level 5-6.", "CookingDomainHeat_PyrokinesisCharge_ProceduralCookingTriggeredAction Description"):
        "▶=subject.it.does:toast= un'area per Pirocinesi al livello 5-6.",
    ("=subject.does:toast= an area with pyrokinesis.", "CookingDomainHeat_PyrokinesisCharge_ProceduralCookingTriggeredAction Notification"):
        "▶=subject.does:toast= un'area con la pirocinesi.",
    ("=subject.it.does:gain= 40-50 Heat Resist for 6 hours.", "CookingDomainHeat_HeatResist_ProceduralCookingTriggeredAction Description"):
        "▶=subject.it.does:gain= 40-50 Resistenza al Calore per 6 ore.",
    ("=subject.does:become= fortified against the heat.", "CookingDomainHeat_HeatResist_ProceduralCookingTriggeredAction Notification"):
        "▶=subject.does:become= protetto contro il calore.",
    ("=subject.it.does:gain= 125-175 Heat Resist for 50 turns.", "CookingDomainHeat_LargeHeatResist_ProceduralCookingTriggeredAction Description"):
        "▶=subject.it.does:gain= 125-175 Resistenza al Calore per 50 turni.",
    ("=subject.does:become= impervious to the heat.", "CookingDomainHeat_LargeHeatResist_ProceduralCookingTriggeredAction Notification"):
        "▶=subject.does:become= immune al calore.",
    ("whenever =subject.thisCreature= =subject.verb:are= set on fire,", "CookingDomainHeat_OnEnflamed Description"):
        "▶ogni volta che =subject.thisCreature= =subject.verb:are= in fiamme,",
    ("whenever =subject.thisCreature= =subject.verb:deal= fire damage, there's a 10% chance", "CookingDomainHeat_OnDealingHeatDamage Description"):
        "▶ogni volta che =subject.thisCreature= =subject.verb:deal= danno da fuoco, c'è il 10% di probabilità che",
    ("=subject.it.does:are= immune to fungal spores for 6 hours.", "CookingDomainFungus_SporeImmunity_ProceduralCookingTriggeredAction Description"):
        "▶=subject.it.does:are= immune alle spore fungine per 6 ore.",

    # ── CookingDomainSpecial ──────────────────────────────────────────────────
    ("...", "CookingDomainSpecial_UnitSlogTransform Popups"):
        "▶...",
    ("...", "CookingDomainSpecial_UnitCrystalTransform Popups"):
        "▶...",

    # ── CookingDomainDensity ──────────────────────────────────────────────────
    ("=bonus.signed= AV permanently", "CookingDomainDensity_UnitPermanentAV Description - Amount known"):
        "▶=bonus.signed= AV in modo permanente",

    # ── BasicCookingEffect ────────────────────────────────────────────────────
    ("=message=\n\n{{W|+10% to natural healing rate for the rest of the day}}", "BasicCookingEffect_Regeneration Popup"):
        "▶=message=\n\n{{W|+10% alla guarigione naturale per il resto del giorno}}",
    ("=message=\n\n{{W|+1 to hit for the rest of the day}}", "BasicCookingEffect_ToHit Popup"):
        "▶=message=\n\n{{W|+1 ai tiri per colpire per il resto del giorno}}",
    ("=message=\n\n{{W|=amount.signed= =stat.Name= for the rest of the day}}", "BasicCookingEffect_RandomStat Popup"):
        "▶=message=\n\n{{W|=amount.signed= =stat.Name= per il resto del giorno}}",
    ("=message=\n\n{{W|=amount.signed= =amount.pluralize:hit point= for the rest of the day}}", "BasicCookingEffect_Hitpoints Popup"):
        "▶=message=\n\n{{W|=amount.signed= punti vita per il resto del giorno}}",

    # ── ProceduralCookingEffectUnitMutation ────────────────────────────────────
    ("=tier.signed= =tier.pluralize:level= to =mutationName=.", "ProceduralCookingEffectUnitMutation Description - Mutation bonus levels"):
        "▶=tier.signed= livelli a =mutationName=.",

    # ── DecoyHologramEmitter ──────────────────────────────────────────────────
    ("Medium", "DecoyHologramEmitter ChargeDraw Stat M"):
        "▶Medio",
    ("Low", "DecoyHologramEmitter ChargeDraw Stat L"):
        "▶Basso",
    ("Light stammers in parallax to form the image of an object. =subject.description.short=", "DecoyHologramEmitter Hologram Description"):
        "▶La luce trema in parallasse per formare l'immagine di un oggetto. =subject.description.short=",
    ("=subject.a.name=", "DecoyHologramEmitter Hologram HologramOf"):
        "▶=subject.a.name=",
    ("An image of =subject.property:HologramOf= appears.", "DecoyHologram Emitter Appear Message"):
        "▶Un'immagine di =subject.property:HologramOf= appare.",
    ("Summon Decoy", "DecoyHologramEmitter Target Picker Label"):
        "▶Evoca Decoy",
    ("That is out of range (=range.things:square=)", "DecoyHologramEmitter Out Of Range"):
        "▶Fuori portata (=range.things:square=)",
    ("=subject.Does:are= still starting up.", "DecoyHologramEmitter Starting Up"):
        "▶=subject.Does:are= ancora in avvio.",
    ("=subject.Does:do= not have enough charge to sustain the hologram.", "DecoyHologramEmitter Not Enough Charge"):
        "▶=subject.Does:do= non ha carica sufficiente per sostenere l'ologramma.",
    ("=subject.Does:are= unresponsive.", "DecoyHologramEmitter Unresponsive"):
        "▶=subject.Does:are= non risponde.",
    ("An image of =subject.property:HologramOf= disappears.", "DecoyHologram Emitter Disappear Message"):
        "▶Un'immagine di =subject.property:HologramOf= scompare.",
    ("Deactivate Holographic Decoy", "DecoyHologramEmitter ActivatedAbilityName Deactivate"):
        "▶Disattiva Decoy Olografico",
    ("Deactivate =subject.basename|strip|title=", "DecoyHologramEmitter ActivatedAbilityName Deactivate With BaseName"):
        "▶Disattiva =subject.basename|strip|title=",
    ("Activate Holographic Decoy", "DecoyHologramEmitter ActivatedAbilityName Activate"):
        "▶Attiva Decoy Olografico",
    ("Activate =subject.basename|strip|title=", "DecoyHologramEmitter ActivatedAbilityName Activate With BaseName"):
        "▶Attiva =subject.basename|strip|title=",

    # ── DeployableInfrastructure ──────────────────────────────────────────────
    ("tech", "DeployableInfrastructure Default Noun"):
        "▶tecnologia",
    ("deploy", "DeployableInfrastructure Default Verb"):
        "▶disponi",
    ("=subject.Itis= rusted...", "DeployableInfrastructure Rust Fail"):
        "▶=subject.Itis= arrugginito...",
    ("=subject.Itis= broken...", "DeployableInfrastructure Broken Fail"):
        "▶=subject.Itis= rotto...",
    ("Deploy", "DeployableInfrastructure Command Name"):
        "▶Disponi",
    ("Deploy =deployNoun|capitalize=", "DeployableInfrastructure Command Name Noun"):
        "▶Disponi =deployNoun|capitalize=",
    ("There is no useful way to =verb= =object.the.name:single= there.", "DeployableInfrastructure No Useful Way"):
        "▶Non c'è modo utile di =verb= =object.the.name:single= lì.",
    ("You =verb= =count= =object.the.name:single==details=.", "DeployableInfrastructure Deploy Message With Details"):
        "▶Disponi =count= =object.the.name:single==details=.",
    ("You =verb= =object.the.name:single=.", "DeployableInfrastructure Deploy Message"):
        "▶Disponi =object.the.name:single=.",
    ("=subject.the.name= =subject.verb#verb= =object.a.name:single=", "DeployableInfraStructure Other Deploy Message"):
        "▶=subject.the.name= =subject.verb#verb= =object.a.name:single=",

    # ── InventoryAbilitySystem ────────────────────────────────────────────────
    ("Access your =subject.name:single:withTitles=", "InventoryAbilitySystem Access your item"):
        "▶Accedi a =subject.name:single:withTitles=",
    ("=subject.name:single:withTitles=", "InventoryAbilitySystem =originalname= snapshot"):
        "▶=subject.name:single:withTitles=",
    ("Name your custom ability", "InventoryAbilitySystem Name your custom ability"):
        "▶Dai un nome all'abilità personalizzata",
    ("Directly access inventory item", "InventoryAbilitySystem ability description"):
        "▶Accesso diretto all'oggetto nell'inventario",
    ("Rename custom ability", "InventoryAbilitySystem Rename custom ability"):
        "▶Rinomina abilità personalizzata",
    ("Remove custom ability", "InventoryAbilitySystem Remove custom ability"):
        "▶Rimuovi abilità personalizzata",
    ("Edit custom ability: =abilityname= (=originalname=)", "InventoryAbilitySystem Edit Ability w/ Ability Name (Original Object Name)"):
        "▶Modifica abilità: =abilityname= (=originalname=)",
    ("Edit custom ability: =abilityname=", "InventoryAbilitySystem Edit Ability w/ Ability Name only"):
        "▶Modifica abilità: =abilityname=",
    ("Removed custom inventory ability: =abilityname=", "InventoryAbilitySystem Removed custom inventory ability"):
        "▶Abilità rimossa: =abilityname=",
    ("{{R|[Inventory Abilities] - Can't find ability for item!}}", "InventoryAbilitySystem can't find ability for item"):
        "▶{{R|[Abilità Inventario] - Impossibile trovare abilità per questo oggetto!}}",

    # ── DynamicQuest ──────────────────────────────────────────────────────────
    ("While visiting an obscure =spice:professions.$profession.guildhall=, =player.name= met with a group of =spice:professions.$profession.plural= and commissioned what came to be known as =item.the.refname=.",
     "FindASpecificItemDynamicQuestTemplate gospel text"):
        "▶Visitando un oscuro =spice:professions.$profession.guildhall=, =player.name= incontrò un gruppo di =spice:professions.$profession.plural= e commissionò ciò che sarebbe diventato noto come =item.the.refname=.",
    ("While visiting an obscure =spice:professions.$profession.guildhall=, =name= met with a group of =spice:professions.$profession.plural= and commissioned what came to be known as =item.the.basename=.",
     "InteractWithAnObjectDynamicQuestTemplate gospelText"):
        "▶Visitando un oscuro =spice:professions.$profession.guildhall=, =name= incontrò un gruppo di =spice:professions.$profession.plural= e commissionò ciò che sarebbe diventato noto come =item.the.basename=.",
    ("Yes. I will =verb= =item.the.basename|strip= as you ask.", "InteractWithAnObjectDynamicQuestTemplate accept choice"):
        "▶Sì. =verb= =item.the.basename|strip= come chiedi.",
    ("No, I will not.", "InteractWithAnObjectDynamicQuestTemplate refuse choice"):
        "▶No, non lo farò.",
    ("I've =verb.pastTense= =item.the.basename|strip=.", "InteractWithAnObjectDynamicQuestTemplate complete option"):
        "▶Ho =verb.pastTense= =item.the.basename|strip=.",
    ("I haven't =verb.pastTense= =item.the.basename|strip= yet.", "InteractWithAnObjectDynamicQuestTemplate incomplete option"):
        "▶Non ho ancora =verb.pastTense= =item.the.basename|strip=.",
    ("You receive =item.a.name=.", "DynamicQuest you recive an item"):
        "▶Ricevi =item.a.name=.",
    ("Accept Quest - reward: recoiler and disk", "DynamicQuest village zero quest reward recoiler"):
        "▶Accetta Quest - ricompensa: recoiler e disco",
    ("Accept Quest - reward: random", "DynamicQuest village zero quest reward random"):
        "▶Accetta Quest - ricompensa: casuale",
    ("=rewardName=", "DynamicQuest award item formatting one"):
        "▶=rewardName=",
    ("=rewardName= {{W|x=entry.count=}}", "DynamicQuest award item formatting many"):
        "▶=rewardName= {{W|x=entry.count=}}",
    ("=entries.commaList=", "DynamicQuest entry list"):
        "▶=entries.commaList=",
    ("Choose a reward", "DynamicQuest choose a reward title"):
        "▶Scegli una ricompensa",
    ("=villageName= recoiler", "DynamicQuest village context village recoiler name"):
        "▶recoiler di =villageName=",

    # ── Game Mechanics / Combat ───────────────────────────────────────────────
    ("Duration", "SprintDurationCollector - Duration stat display name"):
        "▶Durata",
    ("=subject.Does:disarm= =object.the.name= of =object.its.item#weapon=!", "Disarm Message Log"):
        "▶=subject.Does:disarm= =object.the.name= di =object.its.item#weapon=!",
    ("Your =stat.title= returns to normal.", "BoostStatistic Effect Remove Player Message Log"):
        "▶=stat.title= torna alla normalità.",
    ("=subject.does:are= out of your telekinetic range.", "TwiddleObject - Error out of range (telekinetic)"):
        "▶=subject.does:are= fuori dalla tua portata telekinetika.",
    ("You cannot do that from here.", "TwiddleObject - Error out of range"):
        "▶Non puoi farlo da qui.",
    ("=subject.The.name's= irritable genome acts up. =spentPointsReport.join: =", "BuyRandomMutation IrritableGenome picked for you"):
        "▶Il genoma irritabile di =subject.The.name's= si manifesta. =spentPointsReport.join: =",
    ("[{{K|=timeLeft= sec}}]", "BootSequence Display Adjective"):
        "▶[{{K|=timeLeft= sec}}]",
    ("=subject.Its= readout indicates that =subject.its= startup sequence will take an estimated =timeLeft.cardinal= more =timeLeft.pluralize:round=.",
     "Bootsequence Description"):
        "▶Il display di =subject.Its= indica che la sequenza di avvio richiederà circa =timeLeft.cardinal= turni aggiuntivi.",
    ("subject.Does:break=.", "BreakableInMelee Break Message"):
        "▶=subject.Does:break=.",
    ("=subject.Does:plop=.", "BubbleLevel Sound Message"):
        "▶=subject.Does:plop=.",
    ("=subject.Does:make= no sound.", "BubbleLevel No Sound Message"):
        "▶=subject.Does:make= nessun suono.",
    ("butcher", "Butcherable default butcher verb"):
        "▶macella",
    ("=subject.Does#verb= =object.the.name==subject.formatDirection:ifAny#direction|spaceBefore= =amount.cardinal= =result.name|pluralize=.",
     "Butcherable Butcher Message"):
        "▶=subject.Does#verb= =object.the.name==subject.formatDirection:ifAny#direction|spaceBefore= =amount.cardinal= =result.name=.",
    ("=subject.Does#verb= =object.the.name==subject.formatDirection:ifAny#direction|spaceBefore= into =result.a.name=.",
     "Butcherable Butcher Message Amount 1"):
        "▶=subject.Does#verb= =object.the.name==subject.formatDirection:ifAny#direction|spaceBefore= in =result.a.name=.",
    ("=subject.Does:fail= to =verb= anything useful from =object.the.name==subject.formatDirection:ifAny#direction|spaceBefore=.",
     "Butcherable Fail Message"):
        "▶=subject.Does:fail= di ricavare qualcosa di utile da =object.the.name==subject.formatDirection:ifAny#direction|spaceBefore=.",
    ("{{r|=subject.Does:miss= with =subject.its.item#weapon=!}} [=hitResult= vs. =dv=]", "Combat Player Miss Message (with weapon)"):
        "▶{{r|=subject.Does:miss= con =subject.its.item#weapon=!}} [=hitResult= vs. =dv=]",
    ("=subject.Does:miss= you with =subject.its.item#weapon=! [=hitResult= vs. =dv=]", "Combat Attacker Miss Message (with weapon)"):
        "▶=subject.Does:miss= con =subject.its.item#weapon=! [=hitResult= vs. =dv=]",
    ("=subject.Does:dust= =object.a.name=.", "AIUrnDuster Dusting Message Log"):
        "▶=subject.Does:dust= =object.a.name=.",
    ("=subject.Does:ignore= =object.the.name=.", "AIWiring - Ignore Conversation Message"):
        "▶=subject.Does:ignore= =object.the.name=.",
    ("=subject.Does:blink= away from the danger.", "BlinkOnDamage Message Log"):
        "▶=subject.Does:blink= lontano dal pericolo.",
    ("=subject.Does:burn= off =object.a.name=.", "BurnOffGas Message Log"):
        "▶=subject.Does:burn= =object.a.name=.",
    ("delegate for =faction.the.name=", "DelegateSpawner - Social Role (Display Name)"):
        "▶delegato di =faction.the.name=",
    ("grabbed", "Grabber Default StuckAdjective"):
        "▶afferrato",
    ("by", "Grabber Default StuckPreposition"):
        "▶da",
    ("=subject.Does:reflect= =amount= damage back at =object.the.name=.", "ReflectDamage Message Log"):
        "▶=subject.Does:reflect= =amount= danni su =object.the.name=.",
    ("Death has no meaning here.", "RebornOnDeathInThinWorld Popup"):
        "▶La morte non ha significato qui.",
    ("=subject.Does:continue= being.", "RebornOnDeathInThinWorld Message Log"):
        "▶=subject.Does:continue= ad esistere.",
    ("Shields only grant their AV when you successfully block an attack.", "Shield Short Description Rules"):
        "▶Gli scudi conferiscono il proprio AV solo quando blocchi con successo un attacco.",
    ("Axe (cleaves armor on critical hit)", "Axe Weapon Critical Description"):
        "▶Ascia (fende l'armatura al colpo critico)",
    ("=subject.does:teach|strip= you {{W|=skill.name=}}!", "BaseSkill Add Skill Popup (WaterRitual)"):
        "▶=subject.does:teach|strip= {{W|=skill.name=}}!",
    ("You learn {{W|=skill.name=}}!", "BaseSkill Add Skill Popup (Book)"):
        "▶Impari {{W|=skill.name=}}!",
    ("=selected.checkbox.color=  =name= {{K|x=count=}}", "Campfire CookFromIngredients ingredient selector menu"):
        "▶=selected.checkbox.color=  =name= {{K|x=count=}}",
    ("=subject.a.name|strip=", "Cookbook Chef Name"):
        "▶=subject.a.name|strip=",
    ("Harvest Plants", "Harvestry Ability Name"):
        "▶Raccogli Piante",
    (", ", "CookingRecipie - muti-ingredient join string"):
        "▶, ",
    ("Cudgel (dazes on critical hit)", "Cudgel Weapon Critcal Description"):
        "▶Randello (stordisce al colpo critico)",
    ("Dig", "Digging Ability Name"):
        "▶Scava",
    ("Dig To Square", "Digging Movement Capability Description"):
        "▶Scava verso casella",
    ("Dig to where?", "Digging Pick Square Title"):
        "▶Dove scavare?",
    ("Long Blades (increased penetration on critical hit)", "LongBlades Weapon Critical Description"):
        "▶Lame Lunghe (penetrazione aumentata al colpo critico)",
    ("Flurry", "Multiweapon_Flurry TargetPicker Label"):
        "▶Raffica",
    ("Flurry", "Multiweapon_Flurry ActivatedAbility Name"):
        "▶Raffica",
    ("Multiweapon Expertise", "Multiweapon_Flurry Stat Change DueTo (Expertise)"):
        "▶Competenza Multiarmamento",
    ("Multiweapon Mastery", "Multiweapon_Flurry Stat Change DueTo (Mastery)"):
        "▶Maestria Multiarmamento",
    ("You cannot do that while burrowed.", "Multiweapon_Flurry Burrowed Fail"):
        "▶Non puoi farlo mentre sei sotterrato.",
    ("You cannot reach =object.the.name= to attack =object.them=.", "Multiweapon_Flurry Cannot Reach"):
        "▶Non riesci a raggiungere =object.the.name= per attaccare.",
    ("There is nothing there you can attack.", "Multiweapon_Flurry Nothing To Attack"):
        "▶Non c'è nulla lì che puoi attaccare.",
    ("=subject.Does:launch= into a flurry of attacks!", "Multiweapon_Flurry Attack Message"):
        "▶=subject.Does:launch= una raffica di attacchi!",
    ("Akimbo", "Akimbo skill ability name"):
        "▶Akimbo",
    ("Empty the Clips", "EmptyTheClips Ability Name"):
        "▶Svuota i Caricatori",
    ("\nDV penalty and no jumping removed due to Hurdle skill.", "Run Skill Description Postfix (Hurdle)"):
        "▶\nPenalità DV e impossibilità di saltare rimosse per l'abilità Hurdle.",
    ("\nPistol accuracy penalty removed due to Sling and Run skill.", "Run Skill Description Postfix (Pistol)"):
        "▶\nPenalità accuratezza pistola rimossa per l'abilità Sling and Run.",
    ("=displayName= skill", "Conatus - Sprint Duration Bonus Source"):
        "▶abilità =displayName=",
    ("*shook off confusion*", "IronMind particle text"):
        "▶*ha scosso la confusione*",
    ("You muster your will and shake off some of your confusion.", "IronMind message log (partial confusion shake)"):
        "▶Raccogli la volontà e scuoti parte della confusione.",
    ("You muster your will and shake off your confusion.", "IronMind message log"):
        "▶Raccogli la volontà e scuoti la confusione.",
    ("*shook off fear*", "Lionheart particle text"):
        "▶*ha scosso la paura*",
    ("You are already meditating.", "Meditate Fail"):
        "▶Stai già meditando.",
    ("Meditate", "Meditate Ability Name"):
        "▶Medita",
    ("You have no shield to raise.", "ShieldWall Fail - No Shield"):
        "▶Non hai uno scudo da alzare.",
    ("Shield Wall", "ShieldWall Ability Name"):
        "▶Muro di Scudi",
    ("Single Weapon Fighting", "Single Weapon Fighting Ability Name"):
        "▶Combattimento con Arma Singola",
    ("=subject.Does:take= advantage of =subject.their= opponent's reaction to =subject.their= attack! =skills.andList|capitalize= =skills.pluralize:is:are= refreshed.", ""):
        "▶=subject.Does:take= vantaggio dalla reazione dell'avversario all'attacco! =skills.andList|capitalize= viene ricaricato.",
    ("short-blade", "Skill Weapon Class Name"):
        "▶lama corta",
    ("long-blade", "Skill Weapon Class Name"):
        "▶lama lunga",
    ("cudgel", "Skill Weapon Class Name"):
        "▶randello",
    ("axe", "Skill Weapon Class Name"):
        "▶ascia",
    ("pistol", "Skill Weapon Class Name"):
        "▶pistola",
    ("bow and rifle", "Skill Weapon Class Name"):
        "▶arco e fucile",
    ("heavy weapon", "Skill Weapon Class Name"):
        "▶arma pesante",
    ("salt desert", "Survival Skill Terrain Name"):
        "▶deserto salato",
    ("ruins", "Survival Skill Terrain Name"):
        "▶rovine",
    ("plains", "Survival Skill Terrain Name"):
        "▶pianure",
    ("hills and mountains", "Survival Skill Terrain Name"):
        "▶colline e montagne",
    ("desert canyons", "Survival Skill Terrain Name"):
        "▶canyon del deserto",
    ("salt marsh", "Survival Skill Terrain Name"):
        "▶palude salata",
    ("jungle", "Survival Skill Terrain Name"):
        "▶giungla",
    ("rivers and lakes", "Survival Skill Terrain Name"):
        "▶fiumi e laghi",
    ("sprint", "Sprint Behavior verb"):
        "▶scatta",
    ("Rifle through Trash", "TrashRifling Ability Name"):
        "▶Fruga nella Spazzatura",

    # ── Activated Abilities ───────────────────────────────────────────────────
    ("Abilities", "activated ability classes"):
        "▶Abilità",
    ("You have gained the activated ability {{Y|=abilityName=}}.", "ActivatedAbilities - Gained new ability"):
        "▶Hai ottenuto l'abilità attivata {{Y|=abilityName=}}.",
    ("(press =commandKey:CmdAbilities= to use activated abilities)", "ActivatedAbilities - Gained new ability - Hasn't used ability menu much appendix"):
        "▶(premi =commandKey:CmdAbilities= per usare le abilità attivate)",
    ("{{C|=ability.name=}} can't be used at this time.", "ActivatedAbilityEntry cant be used"):
        "▶{{C|=ability.name=}} non può essere usata adesso.",
    ("You must wait {{C|=ability.cooldown.rounds=}} before using {{C|=ability.name=}}.", "ActivatedAbilityEntry cant be used - cooldown"):
        "▶Devi aspettare {{C|=ability.cooldown.rounds=}} prima di usare {{C|=ability.name=}}.",

    # ── Misc ──────────────────────────────────────────────────────────────────
    ("animated", "AnimatedObject DisplayName Adjective"):
        "▶animato",
    ("=name|nameStyle#format=", "NameStyle Naming.xml Format"):
        "▶=name|nameStyle#format=",
    ("Penned with Roll:=roll= Final:=result=", "Stat Debug Penetrated"):
        "▶Penetrato con Tiro:=roll= Finale:=result=",
    ("Didn't pen with =roll= Final:=result=", "Stat Debug Didn't Penetrate"):
        "▶Non penetrato con =roll= Finale:=result=",
    ("Penning Bonus: =bonus= Max: =maxbonus= Used: =used= Target: =target= (Penned =pens.pluralize:time=)", "Stat Debug Penetration Summary"):
        "▶Bonus Penetrazione: =bonus= Max: =maxbonus= Usato: =used= Obiettivo: =target= (Penetrato =pens= volte)",
    ("=who= rolled =naturalroll= =roll|wrap:modified to= on =stat= save =vs.saveThrowVersusDefault|wrap: vs. = =attacker|wrap:from= =using|wrap:(using ::)= with difficulty =difficulty= =moddiff|wrap:modified to=",
     "Stat RollSave SavingThrowDebug"):
        "▶=who= ha tirato =naturalroll= =roll|wrap:modified to= sul tiro salvezza =stat= =vs.saveThrowVersusDefault|wrap: vs. = =attacker|wrap:from= =using|wrap:(using ::)= con difficoltà =difficulty= =moddiff|wrap:modified to=",
    ("=who= =success.if:made:failed= =stat= save =vs.saveThrowVersusDefault|wrap: vs. = =attacker|wrap:from= =using|wrap:(using ::)= =source|wrap:via= on =reallynatural.if:natural= =naturalroll= =roll|wrap:modified to= with difficulty =difficulty= =moddiff|wrap:modified to= =godmode.if:(godmode)=",
     "Stat MakeSave SavingThrowDebug"):
        "▶=who= =success.if:made:failed= il tiro salvezza =stat= =vs.saveThrowVersusDefault|wrap: vs. = =attacker|wrap:from= =using|wrap:(using ::)= =source|wrap:via= su =reallynatural.if:natural= =naturalroll= =roll|wrap:modified to= con difficoltà =difficulty= =moddiff|wrap:modified to= =godmode.if:(modalità dio)=",
    ("=subject.The.name= =subject.directionIfAny= =subject.verb:disappear=.", "Temporary - Disappearing combat log message"):
        "▶=subject.The.name= =subject.directionIfAny= =subject.verb:disappear=.",
    ("=subject.Does:start= interfacing with =object.the.name=.", "AIBarathrumShuttle"):
        "▶=subject.Does:start= a interfacciarsi con =object.the.name=.",
    ("=glyph:AV==av= =glyph:DV==dv=", "Shield Performance Display Name Tag"):
        "▶=glyph:AV==av= =glyph:DV==dv=",
    ("This creature is native to the dimension known as =dimensionName=.", "Extradimensional Creature Short Description"):
        "▶Questa creatura è originaria della dimensione nota come =dimensionName=.",
    ("module", "Robot Mutation Term"):
        "▶modulo",
    ("=subject.The.name= =subject.directionIfAny= =subject.verb:disappear=.", "IfThenElseQuestWidget Tau and Companion Disappearing"):
        "▶=subject.The.name= =subject.directionIfAny= =subject.verb:disappear=.",
    ("[{{=color=|Missing Bit =level=}}]", "BitType Missing Data.xml entry DisplayName"):
        "▶[{{=color=|Bit Mancante =level=}}]",
    ("=item.the.name:single=", "Disassembly Item (fragment)"):
        "▶=item.the.name:single=",
    ("<invalid blueprint>", "TinkerData InvalidBlueprint"):
        "▶<schema non valido>",
    ("Makes a batch of =nummade.cardinal=.", "TinkerData MakesABatchOf"):
        "▶Produce un lotto di =nummade.cardinal=.",
    ("<none>", "TinkerData Description none"):
        "▶<nessuno>",
    ("Pick a Blueprint:", "TinkerData DataDisk PickBlueprint PopupTitle"):
        "▶Scegli uno Schema:",
    ("=cooldown.things:round=", "Replacer =ActivatedAbilityEntry.cooldown.rounds="):
        "▶=cooldown.things:round=",
    ("=subject.fragment:Skin:skin= of =subject.refname=", "Replacer =GameObject.skin.of.name= Proper Name"):
        "▶=subject.fragment:Skin:skin= di =subject.refname=",
    ("=subject.refname= =subject.fragment:Skin:skin=", "Replacer =GameObject.skin.of.name= Not Proper Name"):
        "▶=subject.refname= =subject.fragment:Skin:skin=",
    ("=subject.semantic:HardMaterial:bone= of =subject.refname=", "Replacer =GameObject.bone.of.name= Proper Name"):
        "▶=subject.semantic:HardMaterial:bone= di =subject.refname=",
    ("=subject.refname= =subject.semantic:HardMaterial:bone=", "Replacer =GameObject.skin.of.name= Not Proper Name"):
        "▶=subject.refname= =subject.semantic:HardMaterial:bone=",
    ("you", "Replacer =GameObject.thisCreature= - Player"):
        "▶tu",
    ("=subject.this= =subject.pluralize.word:creature=", "Replacer =GameObject.thisCreature= - Other"):
        "▶=subject.this= creatura",
    ("K", "Delegates Numbers metric suffix for 1000 e.g. K"):
        "▶K",
    ("M", "Delegates Numbers metric suffix for 1000000 e.g. M"):
        "▶M",
    ("=mb:0.00= MB", "Replacer =number.bytes= megabytes"):
        "▶=mb:0.00= MB",
    ("=kb:0= KB", "Replacer =number.bytes= kilobytes"):
        "▶=kb:0= KB",
    ("=num= bytes", "Replacer =number.bytes= bytes"):
        "▶=num= byte",
    ("{{K|| Ingredients |}}", "DelegatesTinkering Cost  Ingredients"):
        "▶{{K|| Ingredienti |}}",
    ("=primaryPlant.semantic:Plank:plank|pluralize|capitalize= of =primaryPlant.refname|strip= have been cut in a =spice:elements.!random.adjectives.!random= style and bound together with =spice:instancesOf.tar.!random= and =secondaryAnimal.skin.of.name|strip=.",
     "VillageBase getAVillageWall planks sinew description"):
        "▶=primaryPlant.semantic:Plank:plank|capitalize= di =primaryPlant.refname|strip= è stato tagliato in stile =spice:elements.!random.adjectives.!random= e legato con =spice:instancesOf.tar.!random= e =secondaryAnimal.skin.of.name|strip=.",
    ("compacted =primaryAnimal.bone.of.name|strip=", "VillageBase getAVillageWall bone display name animal"):
        "▶compatto =primaryAnimal.bone.of.name|strip=",
    ("Crack-stuck =spice:instancesOf.tar.!random= binds together the stiff and =spice:elements.!random.adjectives.!random= =primaryAnimal.semantic:HardMaterial:bone|plural= of =primaryAnimal.refname|strip=.",
     "VillageBase getAVillageWall bone description animal proper name"):
        "▶=spice:instancesOf.tar.!random= incrinato tiene insieme le rigide =spice:elements.!random.adjectives.!random= =primaryAnimal.semantic:HardMaterial:bone|plural= di =primaryAnimal.refname|strip=.",
    ("=terrain.the.name|strip=", "ZoneManager - Terrain Display Name"):
        "▶=terrain.the.name|strip=",
    ("You are sucked through the surface of the sphere!", "WorldTeleporter Message"):
        "▶Vieni risucchiato attraverso la superficie della sfera!",
    ("x=number=", "Stacker - DisplayName Clause"):
        "▶x=number=",
    ("...", "CrematoryMachineRoomTerminal Additional Option"):
        "▶...",
    ("<more...>", ""):
        "▶<altro...>",
    ("in", "Container part - default =preposition="):
        "▶in",
    ("You are too confused to remember what =item.a.name= =item.is.=", ""):
        "▶Sei troppo confuso per ricordare cosa sia =item.a.name=.",
    ("=subject.A.name= =subject.verb#appearVerb==appearExtra|spaceBefore==endmark=.", "DefensiveStasisGenerator Appear Message"):
        "▶=subject.A.name= =subject.verb#appearVerb==appearExtra|spaceBefore==endmark=.",
    ("appear", "DefensiveStasisGenerator Default VerbAppear"):
        "▶appare",
    ("Light stammers in parallax to form the image of an object. =subject.description.short=", "ModQuantumReverb Hologram Description"):
        "▶La luce trema in parallasse per formare l'immagine di un oggetto. =subject.description.short=",
    ("=subject.A.name= =subject.verb:appear=.", "ModQuantumReverb Hologram Appear Message"):
        "▶=subject.A.name= =subject.verb:appear=.",
    ("hologram of =subject.a.name", "ModQuantumReverb Hologram Display Name"):
        "▶ologramma di =subject.a.name",

    # ── Mod Descriptions ──────────────────────────────────────────────────────
    ("{{K|phase-conjugate}}", "ModPhaseConjugate"):
        "▶{{K|phase-conjugate}}",
    ("Phase-conjugate: This explosive shifts phase immediately before detonating.", "ModPhaseConjugate Description"):
        "▶Phase-conjugate: Questo esplosivo cambia fase immediatamente prima della detonazione.",
    ("PhaseRegulator", "ModPhaseHarmonic Techscanning NameForStatus"):
        "▶PhaseRegulator",
    ("{{phase-harmonic|phase-harmonic}}", "ModPhaseHarmonic Display Adjective"):
        "▶{{phase-harmonic|phase-harmonic}}",
    ("Phase-Harmonic: This weapon can affect both in-phase and out-of-phase objects.", "ModPhaseHarmonic Description"):
        "▶Phase-Harmonic: Quest'arma colpisce sia oggetti in fase che fuori fase.",
    ("piping", "ModPiping Display Adjective"):
        "▶con tubature",
    ("Piping: Has hydraulic pipes installed.", "ModPiping Description"):
        "▶Con tubature: Dispone di tubi idraulici installati.",
    ("{{polarized|polarized}}", "ModPolarized Display Adjective"):
        "▶{{polarized|polarizzato}}",
    ("Polarized: The item offers protection against visual flash effects.", "ModPolarized Description"):
        "▶Polarizzato: L'oggetto offre protezione contro gli effetti di bagliore visivo.",
    ("{{psionic|psionic}}", "ModPsionic Display Adjective"):
        "▶{{psionic|psionico}}",
    ("(=remainingDesc=)", "ModPsionic Display Remaining"):
        "▶(=remainingDesc=)",
    ("=subject.Does:disappear=.", "ModPsionic Disappear Message"):
        "▶=subject.Does:disappear=.",
    ("Psionic: This weapon uses the wielder's Ego modifier for penetration bonus instead of Strength mod and attacks MA instead of AV. It will dissipate from the corporeal realm after some use.", "ModPsionic Description"):
        "▶Psionico: Quest'arma usa il modificatore Ego del possessore per il bonus penetrazione invece del modificatore Forza, e attacca MA invece di AV. Si dissolverà dal piano corporeo dopo qualche uso.",
    ("substantial", "ModPsionic Remaining Adjective Full"):
        "▶sostanziale",
    ("lambent", "ModPsionic Remaining Adjective Near Full"):
        "▶lucente",
    ("tenuous", "ModPsionic Remaining Adjective Near Empty"):
        "▶tenue",
    ("insubstantial", "ModPsionic Remaining Adjective Empty"):
        "▶incorporeo",
    ("QuantumReverb", "ModQuantumReverb Techscanning NameForStatus"):
        "▶QuantumReverb",
    ("{{quantumreverb|quantum reverb}}", "ModQuantumReverb Display Adjective"):
        "▶{{quantumreverb|risonanza quantistica}}",
    ("Quantum reverb: When fired, this weapon creates a hologram of its wielder who continues to fire along the same path.", "ModQuantumReverb Description"):
        "▶Risonanza quantistica: Quando sparata, quest'arma crea un ologramma del possessore che continua a sparare lungo la stessa traiettoria.",
    ("{{C|radio-powered}}", "ModRadioPowered Display Adjective"):
        "▶{{C|alimentato via radio}}",
    ("Radio-powered: This item can be recharged via broadcast power.", "ModRadioPowered Description"):
        "▶Alimentato via radio: Questo oggetto può essere ricaricato tramite trasmissione di energia.",
    ("{{B|recycling}}", "ModRecycling Display Adjective"):
        "▶{{B|riciclante}}",
    ("Recycling: This item collects, purifies and stores up to =max.cardinal= =max.pluralize:drams= of the wearer's wastewater.", "ModRecycling Description With Liquid Volume"):
        "▶Riciclante: Questo oggetto raccoglie, purifica e immagazzina fino a =max.cardinal= sorsi di acqua reflua del possessore.",
    ("Recycling: This item collects and purifies the wearer's wastewater.", "ModRecycling Description Without Liquid Volume"):
        "▶Riciclante: Questo oggetto raccoglie e purifica l'acqua reflua del possessore.",
    ("{{refractive|refractive}}", "ModRefractive Display Adjective"):
        "▶{{refractive|rifrattivo}}",
    ("Refractive: This item has a chance to refract light-based attacks.", "ModRefractive Description"):
        "▶Rifrattivo: Questo oggetto ha una probabilità di rifrangere attacchi basati sulla luce.",
    ("Refractive: This item has =refractChance.a.number=% chance to refract light-based attacks.", "ModRefractive Instance Description"):
        "▶Rifrattivo: Questo oggetto ha il =refractChance.a.number=% di probabilità di rifrangere attacchi basati sulla luce.",
    ("reinforced", "ModReinforced Display Adjective"):
        "▶rinforzato",
    ("Reinforced: +1 AV", "ModReinforced Description"):
        "▶Rinforzato: +1 AV",
    ("HeatPump", "ModRelicFreezing Techscanning NameForStatus"):
        "▶HeatPump",
    ("Freezing: When powered, this weapon deals an additional =damage= cold damage on hit.", "ModRelicFreezing Description Tier Positive"):
        "▶Congelante: Quando alimentata, quest'arma infligge =damage= danni da freddo aggiuntivi al colpo.",
    ("Freezing: When powered, this weapon deals cold damage on hit.", "ModRelicFreezing Description Tier Zero"):
        "▶Congelante: Quando alimentata, quest'arma infligge danni da freddo al colpo.",
    ("Freezing: When powered, this weapon deals an additional =damageRange= cold damage on hit.", "ModRelicFreezing Instance Description"):
        "▶Congelante: Quando alimentata, quest'arma infligge =damageRange= danni da freddo aggiuntivi al colpo.",
    ("{{scaled|scaled}}", "ModScaled Display Adjective"):
        "▶{{scaled|squamato}}",
    ("Scaled: This item grants the wearer reputation with unshelled reptiles.", "ModScaled Description"):
        "▶Squamato: Questo oggetto concede al possessore reputazione con i rettili senza guscio.",
    ("Scaled: This item grants the wearer =bonus.signed= reputation with unshelled reptiles.", "ModScaled Instance Description"):
        "▶Squamato: Questo oggetto concede =bonus.signed= di reputazione con i rettili senza guscio.",
    ("scoped", "ModScoped Display Adjective"):
        "▶con mirino",
    ("Scoped: This weapon has increased accuracy.", "ModScoped Description"):
        "▶Con mirino: Quest'arma ha precisione aumentata.",
    ("SereneVisage", "ModSereneVisage Techscanning NameForStatus"):
        "▶SereneVisage",
    ("{{Y|serene}} visage", "ModSereneVisage Display Adjective"):
        "▶visage {{Y|sereno}}",
    ("Serene visage: This item grants bonus Willpower, reduces the cooldown of Meditate by 40 rounds, and is worn on both the head and face. It requires both the head and face to wear.", "ModSereneVisage Description"):
        "▶Visage sereno: Questo oggetto conferisce Volontà bonus, riduce il cooldown di Medita di 40 turni, e si indossa su testa e viso. Richiede entrambi.",
    ("{{Y|serra{{R|t}}ed}}", "ModSerrated Display Adjective"):
        "▶{{Y|serra{{R|t}}ata}}",
    ("Overloaded: This item has increased performance but consumes extra charge, generates heat when used, and has a chance to break relative to its charge draw.", "ModOverloaded Description"):
        "▶Sovraccaricato: Questo oggetto ha prestazioni aumentate ma consuma carica extra, genera calore all'uso e ha una probabilità di rompersi proporzionale al consumo di carica.",
    ("Padding", "ModPadded Techscanning NameForStatus"):
        "▶Imbottitura",
    ("Painted: This item is painted with a scene from the life of the ancient =sultanTerm= {{magenta|=sultan=}}:\n\n=painting=", "Painted Postfix"):
        "▶Dipinto: Questo oggetto è dipinto con una scena della vita dell'antico =sultanTerm= {{magenta|=sultan=}}:\n\n=painting=",

    # ── TrashOracle / misc ────────────────────────────────────────────────────
    ("Chance to reveal secrets via Trash Divining =bonus.sign:decreased by::increased by= =bonus.abs|wrap::%= =conflict.sign:but::and= =by.sign:decreased by:by:increased by= =magnitude.abs|wrap::x=",
     "TrashOracle AppendEffect"):
        "▶Probabilità di rivelare segreti tramite Divinazione della Spazzatura =bonus.sign:decreased by::increased by= =bonus.abs|wrap::%= =conflict.sign:but::and= =by.sign:decreased by:by:increased by= =magnitude.abs|wrap::x=",

    # ── Chargen / Cybernetics ─────────────────────────────────────────────────
    ("=blueprint.description.very.short=\n\n{{rules|=blueprint.part:CyberneticsBaseItem:BehaviorDescription=}}", "Chargen Cybernetics Long Description"):
        "▶=blueprint.description.very.short=\n\n{{rules|=blueprint.part:CyberneticsBaseItem:BehaviorDescription=}}",

    # ── HighScoreScreen error ─────────────────────────────────────────────────
    ("HighScoreScreen FetchLoaderboard ErrorWithStacktrace{{R|Error: \n=stacktrace=}}", ""):
        "▶HighScoreScreen FetchLoaderboard ErrorWithStacktrace{{R|Errore: \n=stacktrace=}}",

    # ── Various UI / short ────────────────────────────────────────────────────
    ("=leaderboard|upper= =friendsOnly.if:(friends only)=", ""):
        "▶=leaderboard|upper= =friendsOnly.if:(solo amici)=",

    # ── TradeScreen ───────────────────────────────────────────────────────────
    ("A-Z", "TradeScreen sort name a-z"):
        "▶A-Z",

    # ── Description ───────────────────────────────────────────────────────────
    ("=subject.they= =subject.verb:gain= +6 AV for 50 turns.", "Description"):
        "▶=subject.they= =subject.verb:gain= +6 AV per 50 turni.",
}


def load_xml(path):
    return etree.parse(str(path), etree.XMLParser(recover=False))


def get_it_text(en_elem):
    """Get Italian translation for an English element."""
    id_ = en_elem.get("ID", "")
    ctx = en_elem.get("Context", "")

    # Normalize multiline IDs
    id_norm = id_.replace("\r\n", "\n").replace("\r", "\n")

    key = (id_norm, ctx)
    if key in TRANSLATIONS:
        return TRANSLATIONS[key]

    # Fallback: try with stripped id
    key2 = (id_norm.strip(), ctx)
    if key2 in TRANSLATIONS:
        return TRANSLATIONS[key2]

    # For strings that are pure templates or formatting (no real English)
    # Passthrough: copy the English value
    en_val = (en_elem.get("Value", "") or en_elem.text or "").strip()
    if en_val.startswith("▶"):
        return en_val  # passthrough

    # If there's no translatable content, passthrough
    return en_val


def main():
    en_tree = load_xml(EN_PATH)
    it_tree = load_xml(IT_PATH)

    en_root = en_tree.getroot()
    it_root = it_tree.getroot()

    def _elem_key(e):
        return (e.get("ID", ""), e.get("Context", ""), e.get("Name", ""))

    en_children = [c for c in en_root if not callable(c.tag)]
    it_keys = {_elem_key(c) for c in it_root if not callable(c.tag)}

    missing = [c for c in en_children if _elem_key(c) not in it_keys]
    print(f"Missing strings to add: {len(missing)}")

    added = 0
    no_translation = 0

    for en_elem in missing:
        # Create a copy of the EN element
        new_elem = copy.deepcopy(en_elem)

        it_text = get_it_text(en_elem)

        # Apply translation: set Value or text
        if new_elem.get("Value") is not None:
            new_elem.set("Value", it_text if it_text.startswith("▶") else "▶" + it_text)
        else:
            new_elem.text = it_text if it_text.startswith("▶") else "▶" + it_text

        # Append to IT root
        it_root.append(new_elem)
        added += 1

        id_ = en_elem.get("ID", "")[:40]
        if not it_text.startswith("▶"):
            no_translation += 1

    # Write the file
    content = IT_PATH.read_text(encoding="utf-8")
    header_end = content.index("?>") + 2
    header = content[:header_end]
    raw = etree.tostring(it_root, encoding="unicode", pretty_print=True)
    IT_PATH.write_text(header + "\n" + raw, encoding="utf-8")

    print(f"Added: {added} strings")
    print(f"Passthroughs (no specific translation): {no_translation}")


if __name__ == "__main__":
    main()
