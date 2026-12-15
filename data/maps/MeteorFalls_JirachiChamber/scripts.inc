MeteorFalls_JirachiChamber_MapScripts::
	.byte 0

@ As the game's event legendaries (DEOXYS, MEW): run from JIRACHI and it is
@ back the next time you come in (FLAG_TEMP_1 holds it gone until then);
@ knock it out and it is back after the next HALL OF FAME. Whenever it is not
@ there, the rock is only a white rock.
MeteorFalls_JirachiChamber_EventScript_WhiteRock::
	lockall
	goto_if_set FLAG_CAUGHT_JIRACHI, MeteorFalls_JirachiChamber_EventScript_ItsAWhiteRock
	goto_if_set FLAG_DEFEATED_JIRACHI, MeteorFalls_JirachiChamber_EventScript_ItsAWhiteRock
	goto_if_set FLAG_TEMP_1, MeteorFalls_JirachiChamber_EventScript_ItsAWhiteRock
	msgbox MeteorFalls_JirachiChamber_Text_WhiteRock, MSGBOX_DEFAULT
	waitse
	playmoncry SPECIES_JIRACHI, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	seteventmon SPECIES_JIRACHI, 40
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	special BattleSetup_StartLegendaryBattle
	waitstate
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_WON, MeteorFalls_JirachiChamber_EventScript_DefeatedJirachi
	goto_if_eq VAR_RESULT, B_OUTCOME_RAN, MeteorFalls_JirachiChamber_EventScript_RanFromJirachi
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, MeteorFalls_JirachiChamber_EventScript_RanFromJirachi
	goto_if_eq VAR_RESULT, B_OUTCOME_MON_TELEPORTED, MeteorFalls_JirachiChamber_EventScript_RanFromJirachi
	setflag FLAG_CAUGHT_JIRACHI
	releaseall
	end

MeteorFalls_JirachiChamber_EventScript_DefeatedJirachi::
	setflag FLAG_DEFEATED_JIRACHI
	releaseall
	end

MeteorFalls_JirachiChamber_EventScript_RanFromJirachi::
	setflag FLAG_TEMP_1
	setvar VAR_0x8004, SPECIES_JIRACHI
	bufferspeciesname STR_VAR_1, VAR_0x8004
	msgbox gText_LegendaryFlewAway, MSGBOX_DEFAULT
	releaseall
	end

MeteorFalls_JirachiChamber_EventScript_ItsAWhiteRock::
	msgbox MeteorFalls_JirachiChamber_Text_ItsAWhiteRock, MSGBOX_DEFAULT
	releaseall
	end

#if GAME_LANGUAGE == LANGUAGE_SPANISH
MeteorFalls_JirachiChamber_Text_WhiteRock:
	.string "Es una roca blanca…\p"
	.string "Un leve calor late en su interior,\n"
	.string "como un corazón…$"
#elif GAME_LANGUAGE == LANGUAGE_FRENCH
MeteorFalls_JirachiChamber_Text_WhiteRock:
	.string "C'est un rocher blanc…\p"
	.string "Une faible chaleur bat en lui,\n"
	.string "comme un cœur…$"
#elif GAME_LANGUAGE == LANGUAGE_ITALIAN
MeteorFalls_JirachiChamber_Text_WhiteRock:
	.string "È una roccia bianca…\p"
	.string "Un debole calore pulsa al suo\n"
	.string "interno, come un battito…$"
#elif GAME_LANGUAGE == LANGUAGE_GERMAN
MeteorFalls_JirachiChamber_Text_WhiteRock:
	.string "Ein weißer Fels…\p"
	.string "Eine leichte Wärme pulsiert darin,\n"
	.string "wie ein Herzschlag…$"
#elif GAME_LANGUAGE == LANGUAGE_JAPANESE
MeteorFalls_JirachiChamber_Text_WhiteRock:
	.string "しろい　いわだ……\p"
	.string "なかから　かすかな　ぬくもりが\n"
	.string "こどうの　ように　つたわってくる……$"
#else
MeteorFalls_JirachiChamber_Text_WhiteRock:
	.string "It's a white rock…\p"
	.string "A faint warmth pulses from\n"
	.string "within, like a heartbeat…$"
#endif

#if GAME_LANGUAGE == LANGUAGE_SPANISH
MeteorFalls_JirachiChamber_Text_ItsAWhiteRock:
	.string "Es una roca blanca.$"
#elif GAME_LANGUAGE == LANGUAGE_FRENCH
MeteorFalls_JirachiChamber_Text_ItsAWhiteRock:
	.string "C'est un rocher blanc.$"
#elif GAME_LANGUAGE == LANGUAGE_ITALIAN
MeteorFalls_JirachiChamber_Text_ItsAWhiteRock:
	.string "È una roccia bianca.$"
#elif GAME_LANGUAGE == LANGUAGE_GERMAN
MeteorFalls_JirachiChamber_Text_ItsAWhiteRock:
	.string "Ein weißer Fels.$"
#elif GAME_LANGUAGE == LANGUAGE_JAPANESE
MeteorFalls_JirachiChamber_Text_ItsAWhiteRock:
	.string "しろい　いわだ$"
#else
MeteorFalls_JirachiChamber_Text_ItsAWhiteRock:
	.string "It's a white rock.$"
#endif
