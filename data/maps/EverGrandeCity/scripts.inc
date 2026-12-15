EverGrandeCity_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, EverGrandeCity_OnTransition
	map_script MAP_SCRIPT_ON_LOAD, EverGrandeCity_OnLoad
	.byte 0

EverGrandeCity_OnTransition:
	call_if_set FLAG_SYS_WEATHER_CTRL, Common_EventScript_SetAbnormalWeather
	setflag FLAG_HIDE_EVER_GRANDE_CITY_GRANDMOTHER
	call_if_set FLAG_SYS_GAME_CLEAR, EverGrandeCity_EventScript_ShowGrandmother
	end

EverGrandeCity_EventScript_ShowGrandmother:
	clearflag FLAG_HIDE_EVER_GRANDE_CITY_GRANDMOTHER
	return

@ Before the League the city is the game's own. After it, the cave mouth
@ over the meadow and the shrine in it, the shrine blue while CELEBI is there.
EverGrandeCity_OnLoad:
	call EverGrandeCity_EventScript_CelebiFlags
	call_if_set FLAG_SYS_GAME_CLEAR, EverGrandeCity_EventScript_DrawShrine
	call_if_set FLAG_CELEBI_SHRINE_RESTORED, EverGrandeCity_EventScript_MeadowBlue
	end

@ CELEBI caught or knocked out: the meadow is not blue (a save from before
@ the meadow faded after the battle still says so); once blue, ever, the
@ grandmother knows.
EverGrandeCity_EventScript_CelebiFlags:
	call_if_set FLAG_CELEBI_SHRINE_RESTORED, EverGrandeCity_EventScript_MeadowWasBlue
	call_if_set FLAG_CAUGHT_CELEBI, EverGrandeCity_EventScript_CelebiDone
	call_if_set FLAG_DEFEATED_CELEBI, EverGrandeCity_EventScript_CelebiDone
	return

EverGrandeCity_EventScript_CelebiDone:
	clearflag FLAG_CELEBI_SHRINE_RESTORED
EverGrandeCity_EventScript_MeadowWasBlue:
	setflag FLAG_CELEBI_MEADOW_BLOOMED
	return

EverGrandeCity_EventScript_DrawShrine:
	setmetatile 7, 5, 0x0A9, TRUE
	setmetatile 8, 5, 0x09F, TRUE
	setmetatile 9, 5, 0x07D, TRUE
	setmetatile 7, 6, 0x074, TRUE
	setmetatile 8, 6, 0x0A7, FALSE
	setmetatile 9, 6, 0x07A, TRUE
	setmetatile 10, 16, 0x2A8, FALSE
	setmetatile 11, 16, 0x2A9, FALSE
	setmetatile 10, 17, 0x2AA, TRUE
	setmetatile 11, 17, 0x2AB, TRUE
	setmetatile 10, 18, 0x2AC, TRUE
	setmetatile 11, 18, 0x2AD, TRUE
	return

@ The meadow's flowers, and the shrine's roof, in their blue.
EverGrandeCity_EventScript_MeadowBlue:
	setmetatile 5, 7, 0x294, FALSE
	setmetatile 8, 7, 0x292, FALSE
	setmetatile 6, 8, 0x294, FALSE
	setmetatile 8, 8, 0x292, FALSE
	setmetatile 9, 8, 0x292, FALSE
	setmetatile 6, 9, 0x295, FALSE
	setmetatile 8, 9, 0x293, FALSE
	setmetatile 9, 9, 0x292, FALSE
	setmetatile 6, 10, 0x296, FALSE
	setmetatile 8, 10, 0x294, FALSE
	setmetatile 9, 10, 0x293, FALSE
	setmetatile 10, 10, 0x292, FALSE
	setmetatile 6, 11, 0x297, FALSE
	setmetatile 8, 11, 0x295, FALSE
	setmetatile 9, 11, 0x294, FALSE
	setmetatile 10, 11, 0x293, FALSE
	setmetatile 11, 11, 0x292, FALSE
	setmetatile 6, 12, 0x290, FALSE
	setmetatile 8, 12, 0x296, FALSE
	setmetatile 9, 12, 0x295, FALSE
	setmetatile 10, 12, 0x294, FALSE
	setmetatile 11, 12, 0x293, FALSE
	setmetatile 8, 13, 0x297, FALSE
	setmetatile 9, 13, 0x296, FALSE
	setmetatile 10, 13, 0x295, FALSE
	setmetatile 11, 13, 0x294, FALSE
	setmetatile 8, 14, 0x290, FALSE
	setmetatile 9, 14, 0x297, FALSE
	setmetatile 10, 14, 0x296, FALSE
	setmetatile 11, 14, 0x295, FALSE
	setmetatile 8, 15, 0x291, FALSE
	setmetatile 9, 15, 0x290, FALSE
	setmetatile 10, 15, 0x297, FALSE
	setmetatile 11, 15, 0x296, FALSE
	setmetatile 12, 15, 0x295, FALSE
	setmetatile 13, 15, 0x294, FALSE
	setmetatile 8, 16, 0x292, FALSE
	setmetatile 9, 16, 0x291, FALSE
	setmetatile 12, 16, 0x296, FALSE
	setmetatile 13, 16, 0x295, FALSE
	setmetatile 8, 17, 0x293, FALSE
	setmetatile 9, 17, 0x292, FALSE
	setmetatile 12, 17, 0x297, FALSE
	setmetatile 13, 17, 0x296, FALSE
	setmetatile 8, 18, 0x294, FALSE
	setmetatile 9, 18, 0x293, FALSE
	setmetatile 12, 18, 0x290, FALSE
	setmetatile 13, 18, 0x297, FALSE
	setmetatile 8, 19, 0x295, FALSE
	setmetatile 9, 19, 0x294, FALSE
	setmetatile 10, 19, 0x293, FALSE
	setmetatile 11, 19, 0x292, FALSE
	setmetatile 12, 19, 0x291, FALSE
	setmetatile 13, 19, 0x290, FALSE
	setmetatile 8, 20, 0x296, FALSE
	setmetatile 9, 20, 0x295, FALSE
	setmetatile 10, 20, 0x294, FALSE
	setmetatile 11, 20, 0x293, FALSE
	setmetatile 12, 20, 0x292, FALSE
	setmetatile 13, 20, 0x291, FALSE
	setmetatile 8, 21, 0x297, FALSE
	setmetatile 9, 21, 0x296, FALSE
	setmetatile 8, 22, 0x290, FALSE
	setmetatile 10, 16, 0x2AE, FALSE
	setmetatile 11, 16, 0x2AF, FALSE
	setmetatile 10, 17, 0x2B0, TRUE
	setmetatile 11, 17, 0x2B1, TRUE
	setmetatile 10, 18, 0x2B2, TRUE
	setmetatile 11, 18, 0x2B3, TRUE
	return

@ ... and back as the game draws them.
EverGrandeCity_EventScript_MeadowOrange:
	setmetatile 5, 7, 0x28C, FALSE
	setmetatile 8, 7, 0x28A, FALSE
	setmetatile 6, 8, 0x28C, FALSE
	setmetatile 8, 8, 0x28A, FALSE
	setmetatile 9, 8, 0x28A, FALSE
	setmetatile 6, 9, 0x28D, FALSE
	setmetatile 8, 9, 0x28B, FALSE
	setmetatile 9, 9, 0x28A, FALSE
	setmetatile 6, 10, 0x28E, FALSE
	setmetatile 8, 10, 0x28C, FALSE
	setmetatile 9, 10, 0x28B, FALSE
	setmetatile 10, 10, 0x28A, FALSE
	setmetatile 6, 11, 0x28F, FALSE
	setmetatile 8, 11, 0x28D, FALSE
	setmetatile 9, 11, 0x28C, FALSE
	setmetatile 10, 11, 0x28B, FALSE
	setmetatile 11, 11, 0x28A, FALSE
	setmetatile 6, 12, 0x288, FALSE
	setmetatile 8, 12, 0x28E, FALSE
	setmetatile 9, 12, 0x28D, FALSE
	setmetatile 10, 12, 0x28C, FALSE
	setmetatile 11, 12, 0x28B, FALSE
	setmetatile 8, 13, 0x28F, FALSE
	setmetatile 9, 13, 0x28E, FALSE
	setmetatile 10, 13, 0x28D, FALSE
	setmetatile 11, 13, 0x28C, FALSE
	setmetatile 8, 14, 0x288, FALSE
	setmetatile 9, 14, 0x28F, FALSE
	setmetatile 10, 14, 0x28E, FALSE
	setmetatile 11, 14, 0x28D, FALSE
	setmetatile 8, 15, 0x289, FALSE
	setmetatile 9, 15, 0x288, FALSE
	setmetatile 10, 15, 0x28F, FALSE
	setmetatile 11, 15, 0x28E, FALSE
	setmetatile 12, 15, 0x28D, FALSE
	setmetatile 13, 15, 0x28C, FALSE
	setmetatile 8, 16, 0x28A, FALSE
	setmetatile 9, 16, 0x289, FALSE
	setmetatile 12, 16, 0x28E, FALSE
	setmetatile 13, 16, 0x28D, FALSE
	setmetatile 8, 17, 0x28B, FALSE
	setmetatile 9, 17, 0x28A, FALSE
	setmetatile 12, 17, 0x28F, FALSE
	setmetatile 13, 17, 0x28E, FALSE
	setmetatile 8, 18, 0x28C, FALSE
	setmetatile 9, 18, 0x28B, FALSE
	setmetatile 12, 18, 0x288, FALSE
	setmetatile 13, 18, 0x28F, FALSE
	setmetatile 8, 19, 0x28D, FALSE
	setmetatile 9, 19, 0x28C, FALSE
	setmetatile 10, 19, 0x28B, FALSE
	setmetatile 11, 19, 0x28A, FALSE
	setmetatile 12, 19, 0x289, FALSE
	setmetatile 13, 19, 0x288, FALSE
	setmetatile 8, 20, 0x28E, FALSE
	setmetatile 9, 20, 0x28D, FALSE
	setmetatile 10, 20, 0x28C, FALSE
	setmetatile 11, 20, 0x28B, FALSE
	setmetatile 12, 20, 0x28A, FALSE
	setmetatile 13, 20, 0x289, FALSE
	setmetatile 8, 21, 0x28F, FALSE
	setmetatile 9, 21, 0x28E, FALSE
	setmetatile 8, 22, 0x288, FALSE
	setmetatile 10, 16, 0x2A8, FALSE
	setmetatile 11, 16, 0x2A9, FALSE
	setmetatile 10, 17, 0x2AA, TRUE
	setmetatile 11, 17, 0x2AB, TRUE
	setmetatile 10, 18, 0x2AC, TRUE
	setmetatile 11, 18, 0x2AD, TRUE
	return

@ SWEET SCENT in the meadow with JIRACHI in the party (fldeff_sweetscent.c):
@ the screen slowly turns white, and comes back with the meadow blue.
EverGrandeCity_EventScript_MeadowBlooms::
	lockall
	playse SE_M_HEAL_BELL
	fadescreenspeed FADE_TO_WHITE, 6
	call EverGrandeCity_EventScript_MeadowBlue
	setflag FLAG_CELEBI_SHRINE_RESTORED
	setflag FLAG_CELEBI_MEADOW_BLOOMED
	special DrawWholeMapView
	waitse
	fadescreenspeed FADE_FROM_WHITE, 6
	releaseall
	end

@ Facing the shrine: an old shrine, or, while the meadow is blue, CELEBI.
@ After the battle, however it ends, the meadow is as it was. CELEBI comes
@ again to SWEET SCENT unless it was caught, or knocked out (until the
@ HALL OF FAME).
EverGrandeCity_EventScript_Shrine::
	lockall
	goto_if_set FLAG_CAUGHT_CELEBI, EverGrandeCity_EventScript_OldShrine
	goto_if_set FLAG_CELEBI_SHRINE_RESTORED, EverGrandeCity_EventScript_Celebi
EverGrandeCity_EventScript_OldShrine:
	msgbox EverGrandeCity_Text_OldShrine, MSGBOX_DEFAULT
	releaseall
	end

EverGrandeCity_EventScript_Celebi::
	waitse
	playmoncry SPECIES_CELEBI, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	seteventmon SPECIES_CELEBI, 40
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	special BattleSetup_StartLegendaryBattle
	waitstate
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_WON, EverGrandeCity_EventScript_DefeatedCelebi
	goto_if_eq VAR_RESULT, B_OUTCOME_RAN, EverGrandeCity_EventScript_RanFromCelebi
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, EverGrandeCity_EventScript_RanFromCelebi
	goto_if_eq VAR_RESULT, B_OUTCOME_MON_TELEPORTED, EverGrandeCity_EventScript_RanFromCelebi
	setflag FLAG_CAUGHT_CELEBI
	goto EverGrandeCity_EventScript_MeadowFades

EverGrandeCity_EventScript_DefeatedCelebi::
	setflag FLAG_DEFEATED_CELEBI
	goto EverGrandeCity_EventScript_MeadowFades

EverGrandeCity_EventScript_RanFromCelebi::
	setvar VAR_0x8004, SPECIES_CELEBI
	bufferspeciesname STR_VAR_1, VAR_0x8004
	msgbox gText_LegendaryFlewAway, MSGBOX_DEFAULT
EverGrandeCity_EventScript_MeadowFades::
	clearflag FLAG_CELEBI_SHRINE_RESTORED
	fadescreenspeed FADE_TO_WHITE, 6
	call EverGrandeCity_EventScript_MeadowOrange
	special DrawWholeMapView
	fadescreenspeed FADE_FROM_WHITE, 6
	releaseall
	end

EverGrandeCity_EventScript_Grandmother::
	lock
	faceplayer
	goto_if_set FLAG_CELEBI_MEADOW_BLOOMED, EverGrandeCity_EventScript_GrandmotherMeadowBlue
	msgbox EverGrandeCity_Text_GrandmotherShrineStory, MSGBOX_DEFAULT
	release
	end

EverGrandeCity_EventScript_GrandmotherMeadowBlue::
	msgbox EverGrandeCity_Text_GrandmotherMeadowBlue, MSGBOX_DEFAULT
	release
	end

EverGrandeCity_EventScript_VictoryRoadSign::
	msgbox EverGrandeCity_Text_EnteringVictoryRoad, MSGBOX_SIGN
	end

EverGrandeCity_EventScript_CitySign::
	msgbox EverGrandeCity_Text_CitySign, MSGBOX_SIGN
	end

EverGrandeCity_EventScript_PokemonLeagueSign::
	msgbox EverGrandeCity_Text_EnteringPokemonLeague, MSGBOX_SIGN
	end

EverGrandeCity_EventScript_SetVisitedEverGrande::
	setflag FLAG_VISITED_EVER_GRANDE_CITY
	setvar VAR_TEMP_1, 1
	end

EverGrandeCity_Text_EnteringVictoryRoad:
	.string "ENTERING VICTORY ROAD$"

EverGrandeCity_Text_EnteringPokemonLeague:
	.string "ENTERING POKéMON LEAGUE\n"
	.string "CENTER GATE$"

EverGrandeCity_Text_CitySign:
	.string "EVER GRANDE CITY\p"
	.string "“The paradise of flowers, the sea,\n"
	.string "and POKéMON.”$"


#if GAME_LANGUAGE == LANGUAGE_SPANISH
EverGrandeCity_Text_GrandmotherShrineStory:
	.string "De pequeña, mi abuela me hablaba\n"
	.string "de un pequeño santuario escondido\l"
	.string "en un prado junto a estas montañas…\p"
	.string "Decía que allí descansa el guardián\n"
	.string "del bosque, y que las flores se\l"
	.string "vuelven azules cuando despierta.\p"
	.string "Un aroma dulce y una estrella de los\n"
	.string "deseos… Eso decía que lo despertaría.$"
#elif GAME_LANGUAGE == LANGUAGE_FRENCH
EverGrandeCity_Text_GrandmotherShrineStory:
	.string "Quand j'étais petite, ma grand-mère\n"
	.string "me parlait d'un petit sanctuaire\l"
	.string "caché dans un pré près des montagnes…\p"
	.string "Le gardien de la forêt y repose,\n"
	.string "disait-elle, et les fleurs deviennent\l"
	.string "bleues quand il se réveille.\p"
	.string "Un doux parfum et une étoile à vœux…\n"
	.string "Voilà ce qui le réveillerait.$"
#elif GAME_LANGUAGE == LANGUAGE_ITALIAN
EverGrandeCity_Text_GrandmotherShrineStory:
	.string "Quand'ero piccola, mia nonna mi\n"
	.string "parlava di un piccolo santuario\l"
	.string "nascosto in un prato tra i monti…\p"
	.string "Diceva che lì riposa il guardiano\n"
	.string "della foresta, e che i fiori\l"
	.string "diventano blu quando si risveglia.\p"
	.string "Un dolce profumo e una stella dei\n"
	.string "desideri… Ecco cosa lo sveglierebbe.$"
#elif GAME_LANGUAGE == LANGUAGE_GERMAN
EverGrandeCity_Text_GrandmotherShrineStory:
	.string "Als ich klein war, erzählte mir\n"
	.string "meine Großmutter von einem kleinen\l"
	.string "Schrein auf einer Wiese bei den Bergen.\p"
	.string "Dort ruhe der Hüter des Waldes,\n"
	.string "sagte sie, und die Blumen würden\l"
	.string "blau, wenn er erwacht.\p"
	.string "Ein süßer Duft und ein Wunschstern…\n"
	.string "Das würde ihn wecken, sagte sie.$"
#elif GAME_LANGUAGE == LANGUAGE_JAPANESE
EverGrandeCity_Text_GrandmotherShrineStory:
	.string "ちいさい　ころ　おばあちゃんが\n"
	.string "はなして　くれたの\p"
	.string "この　やまの　そばの　はらっぱに\n"
	.string "ちいさな　ほこらが　あって\l"
	.string "もりの　まもりがみが　ねむっている……\p"
	.string "まもりがみが　めざめると\n"
	.string "はなが　あおく　そまる　んだって\p"
	.string "あまい　かおりと　ねがいぼし……\n"
	.string "それが　めざめの　あいずだって$"
#else
EverGrandeCity_Text_GrandmotherShrineStory:
	.string "When I was little, my grandmother\n"
	.string "told me of a little shrine hidden\l"
	.string "in a meadow by these mountains…\p"
	.string "The guardian of the forest rests\n"
	.string "there, she said, and the flowers turn\l"
	.string "blue when it awakens.\p"
	.string "A sweet scent, and a wishing star…\n"
	.string "That's what she said would wake it.$"
#endif

#if GAME_LANGUAGE == LANGUAGE_SPANISH
EverGrandeCity_Text_GrandmotherMeadowBlue:
	.string "Así que era verdad…\p"
	.string "Las flores junto a la montaña se\n"
	.string "volvieron azules por un momento.\p"
	.string "El guardián del bosque debe de\n"
	.string "estar cerca.$"
#elif GAME_LANGUAGE == LANGUAGE_FRENCH
EverGrandeCity_Text_GrandmotherMeadowBlue:
	.string "C'était donc vrai…\p"
	.string "Les fleurs au pied de la montagne\n"
	.string "sont devenues bleues un instant.\p"
	.string "Le gardien de la forêt doit être\n"
	.string "tout proche.$"
#elif GAME_LANGUAGE == LANGUAGE_ITALIAN
EverGrandeCity_Text_GrandmotherMeadowBlue:
	.string "Allora era vero…\p"
	.string "I fiori ai piedi del monte sono\n"
	.string "diventati blu per un istante.\p"
	.string "Il guardiano della foresta dev'essere\n"
	.string "vicino.$"
#elif GAME_LANGUAGE == LANGUAGE_GERMAN
EverGrandeCity_Text_GrandmotherMeadowBlue:
	.string "Es war also wahr…\p"
	.string "Die Blumen am Berg sind für einen\n"
	.string "Moment blau geworden.\p"
	.string "Der Hüter des Waldes muss ganz\n"
	.string "in der Nähe sein.$"
#elif GAME_LANGUAGE == LANGUAGE_JAPANESE
EverGrandeCity_Text_GrandmotherMeadowBlue:
	.string "やっぱり　ほんとう　だったのね……\p"
	.string "やまの　そばの　はなが\n"
	.string "いっしゅん　あおく　そまったわ\p"
	.string "もりの　まもりがみが\n"
	.string "ちかくに　いるに　ちがいないわ$"
#else
EverGrandeCity_Text_GrandmotherMeadowBlue:
	.string "So it was true…\p"
	.string "The flowers by the mountain briefly\n"
	.string "turned blue.\p"
	.string "The guardian of the forest must be\n"
	.string "close.$"
#endif

#if GAME_LANGUAGE == LANGUAGE_SPANISH
EverGrandeCity_Text_OldShrine:
	.string "Es un viejo santuario…$"
#elif GAME_LANGUAGE == LANGUAGE_FRENCH
EverGrandeCity_Text_OldShrine:
	.string "C'est un vieux sanctuaire…$"
#elif GAME_LANGUAGE == LANGUAGE_ITALIAN
EverGrandeCity_Text_OldShrine:
	.string "È un vecchio santuario…$"
#elif GAME_LANGUAGE == LANGUAGE_GERMAN
EverGrandeCity_Text_OldShrine:
	.string "Ein alter Schrein…$"
#elif GAME_LANGUAGE == LANGUAGE_JAPANESE
EverGrandeCity_Text_OldShrine:
	.string "ふるい　ほこらだ……$"
#else
EverGrandeCity_Text_OldShrine:
	.string "It's an old shrine…$"
#endif
