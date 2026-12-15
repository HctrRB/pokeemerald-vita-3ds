MeteorFalls_B1F_2R_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, MeteorFalls_B1F_2R_OnTransition
	map_script MAP_SCRIPT_ON_LOAD, MeteorFalls_B1F_2R_OnLoad
	.byte 0

@ The marks are cut into the wall once the Space Center's briefing is heard
@ and Steven beaten in his cave, and are gone once the door has taken their
@ place. Only then is the wall there something to look at: the marks are an
@ invisible object (as the MAGMA note on the Space Center's wall), so plain
@ rock gives no sound when you press A on it.
MeteorFalls_B1F_2R_OnTransition:
	setflag FLAG_HIDE_METEOR_FALLS_B1F_2R_JIRACHI_MARKS
	goto_if_set FLAG_JIRACHI_DOOR_OPEN, MeteorFalls_B1F_2R_EventScript_OnTransitionEnd
	goto_if_unset FLAG_JIRACHI_QUEST_STARTED, MeteorFalls_B1F_2R_EventScript_OnTransitionEnd
	goto_if_unset FLAG_DEFEATED_METEOR_FALLS_STEVEN, MeteorFalls_B1F_2R_EventScript_OnTransitionEnd
	clearflag FLAG_HIDE_METEOR_FALLS_B1F_2R_JIRACHI_MARKS
MeteorFalls_B1F_2R_EventScript_OnTransitionEnd:
	end

MeteorFalls_B1F_2R_OnLoad:
	call_if_set FLAG_JIRACHI_DOOR_OPEN, MeteorFalls_B1F_2R_EventScript_OpenJirachiChamber
	call_if_unset FLAG_HIDE_METEOR_FALLS_B1F_2R_JIRACHI_MARKS, MeteorFalls_B1F_2R_EventScript_ShowMarks
	end

MeteorFalls_B1F_2R_EventScript_ShowMarks:
	setmetatile 5, 2, METATILE_MeteorFalls_JirachiMarks, TRUE
	return

MeteorFalls_B1F_2R_EventScript_OpenJirachiChamber:
	setmetatile 5, 1, METATILE_MeteorFalls_CaveEntrance_Top, TRUE
	setmetatile 4, 2, METATILE_MeteorFalls_CaveEntrance_Left, TRUE
	setmetatile 5, 2, METATILE_MeteorFalls_CaveEntrance_Bottom, FALSE
	setmetatile 6, 2, METATILE_MeteorFalls_CaveEntrance_Right, TRUE
	return

MeteorFalls_B1F_2R_EventScript_Marks::
	lockall
	goto_if_unset FLAG_SYS_GAME_CLEAR, MeteorFalls_B1F_2R_EventScript_MarksHint
	specialvar VAR_RESULT, CheckJirachiCosmicAlignment
	goto_if_eq VAR_RESULT, FALSE, MeteorFalls_B1F_2R_EventScript_MarksHint
	buffermovename STR_VAR_1, MOVE_COSMIC_POWER
	msgbox MeteorFalls_B1F_2R_Text_Marks, MSGBOX_DEFAULT
	msgbox MeteorFalls_B1F_2R_Text_MarksResolve, MSGBOX_DEFAULT
	waitse
	playse SE_BANG
	call MeteorFalls_B1F_2R_EventScript_OpenJirachiChamber
	setflag FLAG_JIRACHI_DOOR_OPEN
	setflag FLAG_HIDE_METEOR_FALLS_STEVENS_CAVE_STEVEN
	setflag FLAG_HIDE_METEOR_FALLS_B1F_2R_JIRACHI_MARKS
	removeobject LOCALID_METEOR_FALLS_B1F_2R_JIRACHI_MARKS
	special DrawWholeMapView
	msgbox MeteorFalls_B1F_2R_Text_DoorOpened, MSGBOX_DEFAULT
	releaseall
	end

MeteorFalls_B1F_2R_EventScript_MarksHint::
	buffermovename STR_VAR_1, MOVE_COSMIC_POWER
	msgbox MeteorFalls_B1F_2R_Text_Marks, MSGBOX_DEFAULT
	releaseall
	end

#if GAME_LANGUAGE == LANGUAGE_SPANISH
MeteorFalls_B1F_2R_Text_Marks:
	.string "Hay unas marcas antiguas talladas\n"
	.string "en la roca: un círculo radiante\l"
	.string "seguido de una luna creciente.\p"
	.string "“El sol va primero.\n"
	.string "La luna camina la última.\l"
	.string "Que uno de ellos use {STR_VAR_1}.”$"
#elif GAME_LANGUAGE == LANGUAGE_FRENCH
MeteorFalls_B1F_2R_Text_Marks:
	.string "D'anciennes marques sont gravées\n"
	.string "dans la roche: un cercle radieux,\l"
	.string "suivi d'un croissant de lune.\p"
	.string "“Le soleil passe en premier.\n"
	.string "La lune marche en dernier.\l"
	.string "Que l'un d'eux use {STR_VAR_1}.”$"
#elif GAME_LANGUAGE == LANGUAGE_ITALIAN
MeteorFalls_B1F_2R_Text_Marks:
	.string "Antichi segni sono incisi nella\n"
	.string "roccia: un cerchio radioso,\l"
	.string "seguito da una falce di luna.\p"
	.string "“Il sole va per primo.\n"
	.string "La luna cammina per ultima.\l"
	.string "Che uno dei due usi {STR_VAR_1}.”$"
#elif GAME_LANGUAGE == LANGUAGE_GERMAN
MeteorFalls_B1F_2R_Text_Marks:
	.string "Alte Zeichen sind tief in die\n"
	.string "Felswand gehauen: ein strahlender\l"
	.string "Kreis, gefolgt von einer Mondsichel.\p"
	.string "“Die Sonne geht voran.\n"
	.string "Der Mond geht als Letzter.\l"
	.string "Einer von ihnen nutze {STR_VAR_1}.”$"
#elif GAME_LANGUAGE == LANGUAGE_JAPANESE
MeteorFalls_B1F_2R_Text_Marks:
	.string "いわの　かべに　ふるい　しるしが\n"
	.string "ふかく　きざまれている\p"
	.string "かがやく　まると　それに　つづく\n"
	.string "みかづき……\p"
	.string "“たいようは　さきを　ゆき\n"
	.string "つきは　さいごを　あゆむ\l"
	.string "いずれかが　{STR_VAR_1}を　ふるえ”$"
#else
MeteorFalls_B1F_2R_Text_Marks:
	.string "Ancient marks are cut deep into\n"
	.string "the rock wall: a radiant circle,\l"
	.string "followed by a crescent moon.\p"
	.string "“The sun goes first.\n"
	.string "The moon walks last.\l"
	.string "Let either wield {STR_VAR_1}.”$"
#endif

#if GAME_LANGUAGE == LANGUAGE_SPANISH
MeteorFalls_B1F_2R_Text_MarksResolve:
	.string "Las marcas responden a tus POKéMON\n"
	.string "con un retumbar sordo…$"
#elif GAME_LANGUAGE == LANGUAGE_FRENCH
MeteorFalls_B1F_2R_Text_MarksResolve:
	.string "Les marques répondent à vos POKéMON\n"
	.string "par un grondement sourd…$"
#elif GAME_LANGUAGE == LANGUAGE_ITALIAN
MeteorFalls_B1F_2R_Text_MarksResolve:
	.string "I segni rispondono ai tuoi POKéMON\n"
	.string "con un cupo rimbombo…$"
#elif GAME_LANGUAGE == LANGUAGE_GERMAN
MeteorFalls_B1F_2R_Text_MarksResolve:
	.string "Die Zeichen antworten deinen\n"
	.string "POKéMON mit einem dumpfen Grollen…$"
#elif GAME_LANGUAGE == LANGUAGE_JAPANESE
MeteorFalls_B1F_2R_Text_MarksResolve:
	.string "しるしが　あなたの　ポケモンに\n"
	.string "こたえるように　ひくく　ひびいた……$"
#else
MeteorFalls_B1F_2R_Text_MarksResolve:
	.string "The marks answer the presence of\n"
	.string "your POKéMON with a low rumble…$"
#endif

#if GAME_LANGUAGE == LANGUAGE_SPANISH
MeteorFalls_B1F_2R_Text_DoorOpened:
	.string "¡La roca se abrió y dejó ver una\n"
	.string "cámara oculta al otro lado!$"
#elif GAME_LANGUAGE == LANGUAGE_FRENCH
MeteorFalls_B1F_2R_Text_DoorOpened:
	.string "La roche s'est fendue et révèle\n"
	.string "une salle cachée au-delà!$"
#elif GAME_LANGUAGE == LANGUAGE_ITALIAN
MeteorFalls_B1F_2R_Text_DoorOpened:
	.string "La roccia si è spaccata, rivelando\n"
	.string "una camera nascosta!$"
#elif GAME_LANGUAGE == LANGUAGE_GERMAN
MeteorFalls_B1F_2R_Text_DoorOpened:
	.string "Der Fels hat sich gespalten und\n"
	.string "gibt eine verborgene Kammer frei!$"
#elif GAME_LANGUAGE == LANGUAGE_JAPANESE
MeteorFalls_B1F_2R_Text_DoorOpened:
	.string "いわが　われて\n"
	.string "かくされた　へやが　あらわれた！$"
#else
MeteorFalls_B1F_2R_Text_DoorOpened:
	.string "The stone split open, revealing\n"
	.string "a hidden chamber beyond!$"
#endif
