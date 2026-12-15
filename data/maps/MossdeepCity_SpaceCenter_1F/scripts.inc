MossdeepCity_SpaceCenter_1F_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, MossdeepCity_SpaceCenter_1F_OnLoad
	map_script MAP_SCRIPT_ON_TRANSITION, MossdeepCity_SpaceCenter_1F_OnTransition
	.byte 0

MossdeepCity_SpaceCenter_1F_OnTransition:
	goto_if_eq VAR_MOSSDEEP_CITY_STATE, 2, MossdeepCity_SpaceCenter_1F_EventScript_MoveObjectsForTeamMagma
	end

MossdeepCity_SpaceCenter_1F_EventScript_MoveObjectsForTeamMagma::
	setobjectxyperm LOCALID_SPACE_CENTER_1F_SAILOR, 1, 9
	setobjectmovementtype LOCALID_SPACE_CENTER_1F_SAILOR, MOVEMENT_TYPE_FACE_RIGHT
	setobjectxyperm LOCALID_SPACE_CENTER_1F_WOMAN, 0, 8
	setobjectmovementtype LOCALID_SPACE_CENTER_1F_WOMAN, MOVEMENT_TYPE_FACE_RIGHT
	setobjectxyperm LOCALID_SPACE_CENTER_1F_OLD_MAN, 1, 6
	setobjectmovementtype LOCALID_SPACE_CENTER_1F_OLD_MAN, MOVEMENT_TYPE_FACE_RIGHT
	setobjectxyperm LOCALID_SPACE_CENTER_1F_SCIENTIST_1, 3, 4
	setobjectmovementtype LOCALID_SPACE_CENTER_1F_SCIENTIST_1, MOVEMENT_TYPE_FACE_RIGHT
	setobjectmovementtype LOCALID_SPACE_CENTER_1F_SCIENTIST_2, MOVEMENT_TYPE_FACE_RIGHT
	goto_if_eq VAR_MOSSDEEP_SPACE_CENTER_STAIR_GUARD_STATE, 1, MossdeepCity_SpaceCenter_1F_EventScript_MoveStairGuardLeft
	goto_if_eq VAR_MOSSDEEP_SPACE_CENTER_STAIR_GUARD_STATE, 2, MossdeepCity_SpaceCenter_1F_EventScript_MoveStairGuardDown
	goto_if_eq VAR_MOSSDEEP_SPACE_CENTER_STAIR_GUARD_STATE, 3, MossdeepCity_SpaceCenter_1F_EventScript_MoveStairGuardRight
	end

MossdeepCity_SpaceCenter_1F_EventScript_MoveStairGuardLeft::
	setobjectxyperm LOCALID_SPACE_CENTER_1F_STAIR_GRUNT, 12, 2
	end

MossdeepCity_SpaceCenter_1F_EventScript_MoveStairGuardDown::
	setobjectxyperm LOCALID_SPACE_CENTER_1F_STAIR_GRUNT, 13, 3
	end

/* Functionally unused. See comment on MossdeepCity_SpaceCenter_1F_EventScript_MoveGruntFromStairsEast*/
MossdeepCity_SpaceCenter_1F_EventScript_MoveStairGuardRight::
	setobjectxyperm LOCALID_SPACE_CENTER_1F_STAIR_GRUNT, 14, 2
	end

MossdeepCity_SpaceCenter_1F_OnLoad:
	goto_if_le VAR_MOSSDEEP_CITY_STATE, 2, MossdeepCity_SpaceCenter_1F_EventScript_SetMagmaNote
	end

MossdeepCity_SpaceCenter_1F_EventScript_SetMagmaNote::
	setmetatile 2, 5, METATILE_Facility_DataPad, TRUE
	return

MossdeepCity_SpaceCenter_1F_EventScript_RocketLaunchCounter::
	lock
	faceplayer
	goto_if_eq VAR_MOSSDEEP_CITY_STATE, 2, MossdeepCity_SpaceCenter_1F_EventScript_RocketLaunchCounterMagma
	dotimebasedevents
	specialvar VAR_RESULT, GetWeekCount
	buffernumberstring STR_VAR_1, VAR_RESULT
	call_if_eq VAR_RESULT, 0, MossdeepCity_SpaceCenter_1F_EventScript_NoLaunchesYet
	call_if_ge VAR_RESULT, 1, MossdeepCity_SpaceCenter_1F_EventScript_ShowLaunchNumber
	closemessage
	applymovement VAR_LAST_TALKED, Common_Movement_FaceOriginalDirection
	waitmovement 0
	release
	end

MossdeepCity_SpaceCenter_1F_EventScript_NoLaunchesYet::
	msgbox MossdeepCity_SpaceCenter_1F_Text_RocketLaunchImminent, MSGBOX_DEFAULT
	return

MossdeepCity_SpaceCenter_1F_EventScript_ShowLaunchNumber::
	msgbox MossdeepCity_SpaceCenter_1F_Text_SuccessfulLaunchNumber, MSGBOX_DEFAULT
	return

MossdeepCity_SpaceCenter_1F_EventScript_RocketLaunchCounterMagma::
	dotimebasedevents
	specialvar VAR_RESULT, GetWeekCount
	buffernumberstring STR_VAR_1, VAR_RESULT
	call_if_eq VAR_RESULT, 0, MossdeepCity_SpaceCenter_1F_EventScript_NoLaunchesYetMagma
	call_if_ge VAR_RESULT, 1, MossdeepCity_SpaceCenter_1F_EventScript_ShowLaunchNumberMagma
	closemessage
	applymovement VAR_LAST_TALKED, Common_Movement_WalkInPlaceFasterRight
	waitmovement 0
	release
	end

MossdeepCity_SpaceCenter_1F_EventScript_NoLaunchesYetMagma::
	msgbox MossdeepCity_SpaceCenter_1F_Text_HaywireButRocketLaunchImminent, MSGBOX_DEFAULT
	return

MossdeepCity_SpaceCenter_1F_EventScript_ShowLaunchNumberMagma::
	msgbox MossdeepCity_SpaceCenter_1F_Text_HaywireButSuccessfulLaunchNumber, MSGBOX_DEFAULT
	return

MossdeepCity_SpaceCenter_1F_EventScript_Scientist::
	lock
	faceplayer
	goto_if_eq VAR_MOSSDEEP_CITY_STATE, 2, MossdeepCity_SpaceCenter_1F_EventScript_ScientistMagma
	goto_if_set FLAG_SYS_GAME_CLEAR, MossdeepCity_SpaceCenter_1F_EventScript_ScientistPostgame
	msgbox MossdeepCity_SpaceCenter_1F_Text_RocketLaunchDemandsPerfection, MSGBOX_DEFAULT
	release
	end

MossdeepCity_SpaceCenter_1F_EventScript_ScientistPostgame::
	goto_if_set FLAG_CAUGHT_JIRACHI, MossdeepCity_SpaceCenter_1F_EventScript_ScientistDeoxysSignal
	setvar VAR_0x8004, SPECIES_JIRACHI
	specialvar VAR_RESULT, CheckSpeciesInParty
	goto_if_eq VAR_RESULT, TRUE, MossdeepCity_SpaceCenter_1F_EventScript_ScientistDeoxysSignal
	msgbox MossdeepCity_SpaceCenter_1F_Text_UnusualSignalBriefing, MSGBOX_DEFAULT
	setflag FLAG_JIRACHI_QUEST_STARTED
	release
	end

MossdeepCity_SpaceCenter_1F_EventScript_ScientistDeoxysSignal::
	goto_if_set FLAG_AURORA_TICKET_GIVEN, MossdeepCity_SpaceCenter_1F_EventScript_ScientistDeoxysReminder
	setvar VAR_0x8004, SPECIES_JIRACHI
	specialvar VAR_RESULT, CheckSpeciesInParty
	call_if_eq VAR_RESULT, TRUE, MossdeepCity_SpaceCenter_1F_EventScript_JirachiResonance
	bufferitemname STR_VAR_1, ITEM_AURORA_TICKET
	msgbox MossdeepCity_SpaceCenter_1F_Text_SecondSignal, MSGBOX_DEFAULT
	checkitem ITEM_AURORA_TICKET
	goto_if_eq VAR_RESULT, TRUE, MossdeepCity_SpaceCenter_1F_EventScript_UnlockBirthIsland
	giveitem ITEM_AURORA_TICKET
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
MossdeepCity_SpaceCenter_1F_EventScript_UnlockBirthIsland:
	setflag FLAG_ENABLE_SHIP_BIRTH_ISLAND
	setflag FLAG_AURORA_TICKET_GIVEN
	release
	end

MossdeepCity_SpaceCenter_1F_EventScript_JirachiResonance::
	msgbox MossdeepCity_SpaceCenter_1F_Text_JirachiResonance, MSGBOX_DEFAULT
	return

MossdeepCity_SpaceCenter_1F_EventScript_ScientistDeoxysReminder::
	bufferitemname STR_VAR_1, ITEM_AURORA_TICKET
	msgbox MossdeepCity_SpaceCenter_1F_Text_SecondSignalReminder, MSGBOX_DEFAULT
	release
	end

MossdeepCity_SpaceCenter_1F_EventScript_ScientistMagma::
	msgbox MossdeepCity_SpaceCenter_1F_Text_MagmaHaveSightsOnSpaceCenter, MSGBOX_DEFAULT
	applymovement VAR_LAST_TALKED, Common_Movement_WalkInPlaceFasterRight
	waitmovement 0
	release
	end

MossdeepCity_SpaceCenter_1F_EventScript_SunStoneMan::
	lock
	faceplayer
	goto_if_eq VAR_MOSSDEEP_CITY_STATE, 2, MossdeepCity_SpaceCenter_1F_EventScript_SunStoneManMagma
	goto_if_set FLAG_RECEIVED_SUN_STONE_MOSSDEEP, MossdeepCity_SpaceCenter_1F_EventScript_GaveSunStone
	msgbox MossdeepCity_SpaceCenter_1F_Text_FoundThisYouCanHaveIt, MSGBOX_DEFAULT
	giveitem ITEM_SUN_STONE
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	setflag FLAG_RECEIVED_SUN_STONE_MOSSDEEP
	msgbox MossdeepCity_SpaceCenter_1F_Text_HoennFamousForMeteorShowers, MSGBOX_DEFAULT
	release
	end

MossdeepCity_SpaceCenter_1F_EventScript_GaveSunStone::
	msgbox MossdeepCity_SpaceCenter_1F_Text_HoennFamousForMeteorShowers, MSGBOX_DEFAULT
	release
	end

MossdeepCity_SpaceCenter_1F_EventScript_SunStoneManMagma::
	goto_if_set FLAG_RECEIVED_SUN_STONE_MOSSDEEP, MossdeepCity_SpaceCenter_1F_EventScript_GaveSunStoneMagma
	msgbox MossdeepCity_SpaceCenter_1F_Text_MagmaCantStealFuelTakeThis, MSGBOX_DEFAULT
	giveitem ITEM_SUN_STONE
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	setflag FLAG_RECEIVED_SUN_STONE_MOSSDEEP
	msgbox MossdeepCity_SpaceCenter_1F_Text_CantStrollOnBeachWithMagma, MSGBOX_DEFAULT
	applymovement VAR_LAST_TALKED, Common_Movement_WalkInPlaceFasterRight
	waitmovement 0
	release
	end

MossdeepCity_SpaceCenter_1F_EventScript_GaveSunStoneMagma::
	msgbox MossdeepCity_SpaceCenter_1F_Text_CantStrollOnBeachWithMagma, MSGBOX_DEFAULT
	applymovement VAR_LAST_TALKED, Common_Movement_WalkInPlaceFasterRight
	waitmovement 0
	release
	end

MossdeepCity_SpaceCenter_1F_EventScript_Woman::
	lock
	faceplayer
	goto_if_set FLAG_SYS_GAME_CLEAR, MossdeepCity_SpaceCenter_1F_EventScript_WomanNormal
	goto_if_eq VAR_MOSSDEEP_CITY_STATE, 2, MossdeepCity_SpaceCenter_1F_EventScript_WomanMagma
	goto_if_lt VAR_MOSSDEEP_CITY_STATE, 2, MossdeepCity_SpaceCenter_1F_EventScript_WomanNormal
	goto MossdeepCity_SpaceCenter_1F_EventScript_WomanMagma
	end

MossdeepCity_SpaceCenter_1F_EventScript_WomanNormal::
	msgbox MossdeepCity_SpaceCenter_1F_Text_DidPokemonComeFromSpace, MSGBOX_DEFAULT
	release
	end

MossdeepCity_SpaceCenter_1F_EventScript_WomanMagma::
	msgbox MossdeepCity_SpaceCenter_1F_Text_AquaShouldBeatMagma, MSGBOX_DEFAULT
	release
	end

MossdeepCity_SpaceCenter_1F_EventScript_OldMan::
	lock
	faceplayer
	goto_if_set FLAG_SYS_GAME_CLEAR, MossdeepCity_SpaceCenter_1F_EventScript_OldManNormal
	goto_if_eq VAR_MOSSDEEP_CITY_STATE, 2, MossdeepCity_SpaceCenter_1F_EventScript_OldManMagma
	goto_if_lt VAR_MOSSDEEP_CITY_STATE, 2, MossdeepCity_SpaceCenter_1F_EventScript_OldManNormal
	goto MossdeepCity_SpaceCenter_1F_EventScript_OldManMagma
	end

MossdeepCity_SpaceCenter_1F_EventScript_OldManNormal::
	msgbox MossdeepCity_SpaceCenter_1F_Text_RocketsBoggleMyMind, MSGBOX_DEFAULT
	closemessage
	applymovement VAR_LAST_TALKED, Common_Movement_FaceOriginalDirection
	waitmovement 0
	release
	end

MossdeepCity_SpaceCenter_1F_EventScript_OldManMagma::
	msgbox MossdeepCity_SpaceCenter_1F_Text_MagmaWantsToSpoilMyDream, MSGBOX_DEFAULT
	closemessage
	applymovement VAR_LAST_TALKED, Common_Movement_FaceOriginalDirection
	waitmovement 0
	release
	end

MossdeepCity_SpaceCenter_1F_EventScript_Steven::
	lock
	faceplayer
	msgbox MossdeepCity_SpaceCenter_1F_Text_StevenMagmaCantBeAllowedToTakeFuel, MSGBOX_DEFAULT
	applymovement VAR_LAST_TALKED, Common_Movement_FaceOriginalDirection
	waitmovement 0
	release
	end

MossdeepCity_SpaceCenter_1F_EventScript_MagmaNote::
	lockall
	msgbox MossdeepCity_SpaceCenter_1F_Text_MagmaIntentToStealNotice, MSGBOX_DEFAULT
	releaseall
	end

MossdeepCity_SpaceCenter_1F_EventScript_Grunt3::
	trainerbattle_single TRAINER_GRUNT_SPACE_CENTER_3, MossdeepCity_SpaceCenter_1F_Text_Grunt3Intro, MossdeepCity_SpaceCenter_1F_Text_Grunt3Defeat
	msgbox MossdeepCity_SpaceCenter_1F_Text_Grunt3PostBattle, MSGBOX_AUTOCLOSE
	end

MossdeepCity_SpaceCenter_1F_EventScript_Grunt1::
	trainerbattle_single TRAINER_GRUNT_SPACE_CENTER_1, MossdeepCity_SpaceCenter_1F_Text_Grunt1Intro, MossdeepCity_SpaceCenter_1F_Text_Grunt1Defeat
	msgbox MossdeepCity_SpaceCenter_1F_Text_Grunt1PostBattle, MSGBOX_AUTOCLOSE
	end

MossdeepCity_SpaceCenter_1F_EventScript_Grunt4::
	trainerbattle_single TRAINER_GRUNT_SPACE_CENTER_4, MossdeepCity_SpaceCenter_1F_Text_Grunt4Intro, MossdeepCity_SpaceCenter_1F_Text_Grunt4Defeat
	msgbox MossdeepCity_SpaceCenter_1F_Text_Grunt4PostBattle, MSGBOX_AUTOCLOSE
	end

MossdeepCity_SpaceCenter_1F_EventScript_Grunt2::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_GRUNT_SPACE_CENTER_1F, MossdeepCity_SpaceCenter_1F_EventScript_Grunt2Defeated
	msgbox MossdeepCity_SpaceCenter_1F_Text_Grunt2Intro, MSGBOX_DEFAULT
	trainerbattle_no_intro TRAINER_GRUNT_SPACE_CENTER_2, MossdeepCity_SpaceCenter_1F_Text_Grunt2Defeat
	setflag FLAG_DEFEATED_GRUNT_SPACE_CENTER_1F
	copyobjectxytoperm LOCALID_SPACE_CENTER_1F_STAIR_GRUNT
	switch VAR_FACING
	case DIR_WEST, MossdeepCity_SpaceCenter_1F_EventScript_MoveGruntFromStairsWest
#ifdef BUGFIX
	case DIR_EAST, MossdeepCity_SpaceCenter_1F_EventScript_MoveGruntFromStairsEast
#else
	case DIR_WEST, MossdeepCity_SpaceCenter_1F_EventScript_MoveGruntFromStairsEast
#endif
	applymovement LOCALID_SPACE_CENTER_1F_STAIR_GRUNT, MossdeepCity_SpaceCenter_1F_Movement_MoveGruntFromStairs
	waitmovement 0
	setvar VAR_MOSSDEEP_SPACE_CENTER_STAIR_GUARD_STATE, 2
	release
	end

MossdeepCity_SpaceCenter_1F_EventScript_Grunt2Defeated::
	msgbox MossdeepCity_SpaceCenter_1F_Text_Grunt2PostBattle, MSGBOX_DEFAULT
	release
	end

MossdeepCity_SpaceCenter_1F_EventScript_MoveGruntFromStairsWest::
	applymovement LOCALID_SPACE_CENTER_1F_STAIR_GRUNT, MossdeepCity_SpaceCenter_1F_Movement_MoveGruntFromStairsWest
	waitmovement 0
	setvar VAR_MOSSDEEP_SPACE_CENTER_STAIR_GUARD_STATE, 1
	release
	end

/* Functionally unused by mistake. The movement is handled anyway after the switch (see above)*/
/* This also means VAR_MOSSDEEP_SPACE_CENTER_STAIR_GUARD_STATE can never be 3*/
MossdeepCity_SpaceCenter_1F_EventScript_MoveGruntFromStairsEast::
	applymovement LOCALID_SPACE_CENTER_1F_STAIR_GRUNT, MossdeepCity_SpaceCenter_1F_Movement_MoveGruntFromStairsEast
	waitmovement 0
	setvar VAR_MOSSDEEP_SPACE_CENTER_STAIR_GUARD_STATE, 3
	release
	end

MossdeepCity_SpaceCenter_1F_Movement_MoveGruntFromStairsWest:
	lock_facing_direction
	walk_left
	unlock_facing_direction
	step_end

/* Functionally unused. See above*/
MossdeepCity_SpaceCenter_1F_Movement_MoveGruntFromStairsEast:
	lock_facing_direction
	walk_right
	unlock_facing_direction
	step_end

/* This was meant to only handle the player facing North, but by mistake(?) it also handles the player facing East*/
MossdeepCity_SpaceCenter_1F_Movement_MoveGruntFromStairs:
	face_left
	lock_facing_direction
	walk_right
	unlock_facing_direction
	step_end

MossdeepCity_SpaceCenter_1F_Text_RocketLaunchImminent:
	.string "The rocket's launch is imminent!$"

MossdeepCity_SpaceCenter_1F_Text_SuccessfulLaunchNumber:
	.string "The rocket launched safely!\n"
	.string "That's successful launch no. {STR_VAR_1}!$"

MossdeepCity_SpaceCenter_1F_Text_HaywireButRocketLaunchImminent:
	.string "I know that things are a little\n"
	.string "haywire right now, but…\p"
	.string "The rocket's launch is imminent!$"

MossdeepCity_SpaceCenter_1F_Text_HaywireButSuccessfulLaunchNumber:
	.string "I know that things are a little\n"
	.string "haywire right now, but…\p"
	.string "The rocket launched safely!\n"
	.string "That's successful launch no. {STR_VAR_1}!$"

MossdeepCity_SpaceCenter_1F_Text_RocketLaunchDemandsPerfection:
	.string "A rocket launch demands perfection.\n"
	.string "Not even a 1% margin of error is allowed.\p"
	.string "Even if it's 99% okay, the whole thing\n"
	.string "is useless if 1% happens to be no good.\p"
	.string "Despite that, we never stop trying.\n"
	.string "Why? It's a dream that never ends.$"

MossdeepCity_SpaceCenter_1F_Text_MagmaHaveSightsOnSpaceCenter:
	.string "Those MAGMA thugs have their sights\n"
	.string "set on our SPACE CENTER.\p"
	.string "But we can't allow anything that minor\n"
	.string "to interfere with our rocket launch!$"

MossdeepCity_SpaceCenter_1F_Text_FoundThisYouCanHaveIt:
	.string "I was taking a stroll down the beach\n"
	.string "when I found this.\p"
	.string "It's not anything I need, so you can\n"
	.string "have it.$"

MossdeepCity_SpaceCenter_1F_Text_HoennFamousForMeteorShowers:
	.string "The HOENN region has been famous for \n"
	.string "its meteor showers for a long time.$"

MossdeepCity_SpaceCenter_1F_Text_MagmaCantStealFuelTakeThis:
	.string "TEAM MAGMA can't be allowed to steal\n"
	.string "the rocket fuel.\p"
	.string "Oh, by the way, you can have this stone\n"
	.string "I found on the beach.$"

MossdeepCity_SpaceCenter_1F_Text_CantStrollOnBeachWithMagma:
	.string "With TEAM MAGMA around, I guess\n"
	.string "strolls on the beach aren't safe.$"

#if GAME_LANGUAGE == LANGUAGE_SPANISH
MossdeepCity_SpaceCenter_1F_Text_UnusualSignalBriefing:
	.string "Aquí perseguimos el espacio con\n"
	.string "cohetes. Pero últimamente son las\l"
	.string "rocas las que hablan.\p"
	.string "Nuestros instrumentos captan una\n"
	.string "débil señal de origen geológico.\l"
	.string "Viene del fondo de la CASCADA METEORO.\p"
	.string "Rocas del espacio, enterradas en\n"
	.string "las rocas de nuestro mundo…\p"
	.string "Se nos escapa. Somos científicos\n"
	.string "de cohetes, no expertos en rocas.\p"
	.string "¡Ojalá conociéramos a alguno!\n"
	.string "¿MÁXIMO, tal vez? Iba a la cascada\l"
	.string "a estudiar los estratos.$"
#elif GAME_LANGUAGE == LANGUAGE_FRENCH
MossdeepCity_SpaceCenter_1F_Text_UnusualSignalBriefing:
	.string "Ici, on explore l'espace avec des\n"
	.string "fusées. Mais ces temps-ci, ce sont\l"
	.string "les roches qui parlent.\p"
	.string "Nos instruments captent un faible\n"
	.string "signal d'origine géologique.\l"
	.string "Il vient du fond de la CASCADE MÉTÉORE.\p"
	.string "Des roches venues de l'espace,\n"
	.string "enfouies dans celles de notre monde…\p"
	.string "Ça nous dépasse. On est experts en\n"
	.string "fusées, pas en roches.\p"
	.string "Si seulement on connaissait un expert!\n"
	.string "PIERRE, peut-être? Il allait étudier\l"
	.string "les strates de la cascade.$"
#elif GAME_LANGUAGE == LANGUAGE_ITALIAN
MossdeepCity_SpaceCenter_1F_Text_UnusualSignalBriefing:
	.string "Qui inseguiamo lo spazio con i\n"
	.string "razzi. Ma ultimamente sono le rocce\l"
	.string "a parlare.\p"
	.string "I nostri strumenti rilevano un\n"
	.string "debole segnale di origine geologica.\l"
	.string "Viene dal fondo delle CASCATE METEORA.\p"
	.string "Rocce dallo spazio, sepolte nelle\n"
	.string "rocce del nostro mondo…\p"
	.string "È al di là di noi. Siamo esperti di\n"
	.string "razzi, non di rocce.\p"
	.string "Se solo conoscessimo un esperto!\n"
	.string "ROCCO, forse? Era diretto alle\l"
	.string "cascate per studiarne gli strati.$"
#elif GAME_LANGUAGE == LANGUAGE_GERMAN
MossdeepCity_SpaceCenter_1F_Text_UnusualSignalBriefing:
	.string "Hier erforschen wir das All mit\n"
	.string "Raketen. Doch neuerdings sind es\l"
	.string "die Steine, die sprechen.\p"
	.string "Unsere Instrumente empfangen ein\n"
	.string "schwaches Signal aus dem Gestein.\l"
	.string "Es kommt tief aus den METEORFÄLLEN.\p"
	.string "Steine aus dem All, begraben in den\n"
	.string "Steinen unserer eigenen Welt…\p"
	.string "Das übersteigt uns. Wir sind\n"
	.string "Raketenforscher, keine Steinkenner.\p"
	.string "Wenn wir nur einen fragen könnten!\n"
	.string "Vielleicht TROY? Er wollte in den\l"
	.string "Fällen die Gesteinsschichten prüfen.$"
#elif GAME_LANGUAGE == LANGUAGE_JAPANESE
MossdeepCity_SpaceCenter_1F_Text_UnusualSignalBriefing:
	.string "ここでは　ロケットで　うちゅうを\n"
	.string "おいかけて　いるんだが\l"
	.string "さいきんは　いしが　しゃべるんだ\p"
	.string "けいきが　かすかな　しんごうを\n"
	.string "とらえた　じめんの　なかからだ\l"
	.string "りゅうせいのたきの　おくから　だよ\p"
	.string "うちゅうから　きた　いしが\n"
	.string "この　せかいの　いしに　うまってる……\p"
	.string "ボクらには　わからない\n"
	.string "ロケットの　せんもんか　だからね\p"
	.string "いしに　くわしい　ひとが　いれば！\n"
	.string "ダイゴさん　なら　どうだろう？\l"
	.string "たきの　ちそうを　しらべに　いったよ$"
#else
MossdeepCity_SpaceCenter_1F_Text_UnusualSignalBriefing:
	.string "We chase space here with rockets.\n"
	.string "But lately, the rocks are the ones\l"
	.string "talking.\p"
	.string "Our instruments register a faint\n"
	.string "signal, geological in origin.\l"
	.string "It comes from deep in METEOR FALLS.\p"
	.string "Rocks from space, buried in rocks\n"
	.string "of our own world…\p"
	.string "It's beyond us. We're rocket\n"
	.string "scientists, not rock experts.\p"
	.string "If only we knew one we could ask!\n"
	.string "STEVEN, perhaps? He was headed\l"
	.string "for the falls to study the strata.$"
#endif

#if GAME_LANGUAGE == LANGUAGE_SPANISH
MossdeepCity_SpaceCenter_1F_Text_JirachiResonance:
	.string "¡Tú… lo has atrapado!\n"
	.string "¡El POKéMON de la cascada!\p"
	.string "¡Mira los instrumentos! En cuanto\n"
	.string "JIRACHI entró, la señal se\l"
	.string "disparó.\p"
	.string "JIRACHI es un deseo hecho de\n"
	.string "espacio. Claro que oiría otra voz\l"
	.string "que llega del vacío.$"
#elif GAME_LANGUAGE == LANGUAGE_FRENCH
MossdeepCity_SpaceCenter_1F_Text_JirachiResonance:
	.string "Vous… vous l'avez capturé!\n"
	.string "Le POKéMON de la cascade!\p"
	.string "Regardez les instruments! Dès que\n"
	.string "JIRACHI est entré, le signal a\l"
	.string "bondi.\p"
	.string "JIRACHI est un vœu fait d'espace.\n"
	.string "Bien sûr qu'il entendrait une autre\l"
	.string "voix venue du vide.$"
#elif GAME_LANGUAGE == LANGUAGE_ITALIAN
MossdeepCity_SpaceCenter_1F_Text_JirachiResonance:
	.string "Tu… l'hai catturato!\n"
	.string "Il POKéMON delle cascate!\p"
	.string "Guarda gli strumenti! Appena\n"
	.string "JIRACHI è entrato, il segnale è\l"
	.string "schizzato in alto.\p"
	.string "JIRACHI è un desiderio fatto di\n"
	.string "spazio. Certo che sentirebbe un'altra\l"
	.string "voce dal vuoto.$"
#elif GAME_LANGUAGE == LANGUAGE_GERMAN
MossdeepCity_SpaceCenter_1F_Text_JirachiResonance:
	.string "Du… du hast es gefangen!\n"
	.string "Das POKéMON aus den Fällen!\p"
	.string "Sieh nur, die Instrumente! Kaum war\n"
	.string "JIRACHI im Raum, schoss das Signal\l"
	.string "in die Höhe.\p"
	.string "JIRACHI ist ein Wunsch aus dem All.\n"
	.string "Natürlich hört es eine andere\l"
	.string "Stimme aus der Leere.$"
#elif GAME_LANGUAGE == LANGUAGE_JAPANESE
MossdeepCity_SpaceCenter_1F_Text_JirachiResonance:
	.string "きみ……　つかまえたのか！\n"
	.string "たきの　ポケモンを！\p"
	.string "みてくれ　けいきを！\n"
	.string "ジラーチが　へやに　はいった　とたん\l"
	.string "しんごうが　はねあがった！\p"
	.string "ジラーチは　うちゅうから　うまれた\n"
	.string "ねがい　そのもの\l"
	.string "べつの　こえが　きこえて　とうぜんだ$"
#else
MossdeepCity_SpaceCenter_1F_Text_JirachiResonance:
	.string "You… you've caught it!\n"
	.string "The POKéMON from the falls!\p"
	.string "Look -- the instruments! The moment\n"
	.string "JIRACHI entered the room, the signal\l"
	.string "spiked.\p"
	.string "JIRACHI is a wish made of space.\n"
	.string "Of course it would hear another\l"
	.string "voice from the void.$"
#endif

#if GAME_LANGUAGE == LANGUAGE_SPANISH
MossdeepCity_SpaceCenter_1F_Text_SecondSignal:
	.string "Hay una segunda señal. Mucho más\n"
	.string "fuerte que la primera.\p"
	.string "No viene de la CASCADA METEORO.\n"
	.string "Viene del mar… de una isla que no\l"
	.string "aparece en ninguna de nuestras\l"
	.string "cartas.\p"
	.string "Toma este {STR_VAR_1}. El ferry\n"
	.string "del puerto de CALAGUA lo acepta.\p"
	.string "Lo que sea que envió esa señal…\n"
	.string "está esperando a que lo encuentren.$"
#elif GAME_LANGUAGE == LANGUAGE_FRENCH
MossdeepCity_SpaceCenter_1F_Text_SecondSignal:
	.string "Il y a un second signal. Bien plus\n"
	.string "fort que le premier.\p"
	.string "Il ne vient pas de la CASCADE\n"
	.string "MÉTÉORE. Il vient de la mer…\l"
	.string "d'une île qui ne figure sur\l"
	.string "aucune de nos cartes.\p"
	.string "Prenez ce {STR_VAR_1}. Le ferry\n"
	.string "du port de NÉNUCRIQUE l'accepte.\p"
	.string "Ce qui a envoyé ce signal…\n"
	.string "attend d'être découvert.$"
#elif GAME_LANGUAGE == LANGUAGE_ITALIAN
MossdeepCity_SpaceCenter_1F_Text_SecondSignal:
	.string "C'è un secondo segnale. Molto più\n"
	.string "forte del primo.\p"
	.string "Non viene dalle CASCATE METEORA.\n"
	.string "Viene dal mare… da un'isola che\l"
	.string "non compare su nessuna delle\l"
	.string "nostre carte.\p"
	.string "Prendi questo {STR_VAR_1}. Il\n"
	.string "traghetto di PORTO ALGHEPOLI lo\l"
	.string "accetta.\p"
	.string "Ciò che ha inviato quel segnale…\n"
	.string "aspetta di essere trovato.$"
#elif GAME_LANGUAGE == LANGUAGE_GERMAN
MossdeepCity_SpaceCenter_1F_Text_SecondSignal:
	.string "Es gibt ein zweites Signal. Viel\n"
	.string "stärker als das erste.\p"
	.string "Es kommt nicht aus den\n"
	.string "METEORFÄLLEN. Es kommt vom Meer…\l"
	.string "von einer Insel, die auf keiner\l"
	.string "unserer Karten steht.\p"
	.string "Nimm dieses {STR_VAR_1}. Die Fähre\n"
	.string "im Hafen von SEEGRASULB CITY nimmt es.\p"
	.string "Was auch immer dieses Signal\n"
	.string "sendet… es wartet darauf, gefunden\l"
	.string "zu werden.$"
#elif GAME_LANGUAGE == LANGUAGE_JAPANESE
MossdeepCity_SpaceCenter_1F_Text_SecondSignal:
	.string "2つめの　しんごうが　ある\n"
	.string "1つめより　ずっと　つよい\p"
	.string "りゅうせいのたき　からじゃない\n"
	.string "うみから……　ボクらの　ちずに\l"
	.string "ない　しまから　とどいて　いるんだ\p"
	.string "この　{STR_VAR_1}を　もっていって\n"
	.string "ミナモの　みなとの　ふねに　のれる\p"
	.string "しんごうを　おくった　なにかが……\n"
	.string "みつけられるのを　まっている$"
#else
MossdeepCity_SpaceCenter_1F_Text_SecondSignal:
	.string "There is a second signal. Far\n"
	.string "stronger than the first.\p"
	.string "It does not come from METEOR\n"
	.string "FALLS. It comes from the sea --\l"
	.string "from an island that appears on no\l"
	.string "chart we hold.\p"
	.string "Take this {STR_VAR_1}. The ferry\n"
	.string "at LILYCOVE HARBOR honors it.\p"
	.string "Whatever sent that signal… it is\n"
	.string "waiting to be found.$"
#endif

#if GAME_LANGUAGE == LANGUAGE_SPANISH
MossdeepCity_SpaceCenter_1F_Text_SecondSignalReminder:
	.string "La segunda señal aún late, allá\n"
	.string "en el mar.\p"
	.string "El ferry del puerto de CALAGUA\n"
	.string "acepta tu {STR_VAR_1}.\p"
	.string "Una isla que no sale en ninguna\n"
	.string "carta… y una voz del vacío.$"
#elif GAME_LANGUAGE == LANGUAGE_FRENCH
MossdeepCity_SpaceCenter_1F_Text_SecondSignalReminder:
	.string "Le second signal bat toujours,\n"
	.string "au large.\p"
	.string "Le ferry du port de NÉNUCRIQUE\n"
	.string "accepte votre {STR_VAR_1}.\p"
	.string "Une île absente de nos cartes…\n"
	.string "et une voix venue du vide.$"
#elif GAME_LANGUAGE == LANGUAGE_ITALIAN
MossdeepCity_SpaceCenter_1F_Text_SecondSignalReminder:
	.string "Il secondo segnale pulsa ancora,\n"
	.string "al largo.\p"
	.string "Il traghetto di PORTO ALGHEPOLI\n"
	.string "accetta il tuo {STR_VAR_1}.\p"
	.string "Un'isola che non è su nessuna\n"
	.string "carta… e una voce dal vuoto.$"
#elif GAME_LANGUAGE == LANGUAGE_GERMAN
MossdeepCity_SpaceCenter_1F_Text_SecondSignalReminder:
	.string "Das zweite Signal pulsiert noch\n"
	.string "immer, draußen auf dem Meer.\p"
	.string "Die Fähre in SEEGRASULB CITY\n"
	.string "nimmt dein {STR_VAR_1}.\p"
	.string "Eine Insel, die auf keiner Karte\n"
	.string "steht… und eine Stimme aus der Leere.$"
#elif GAME_LANGUAGE == LANGUAGE_JAPANESE
MossdeepCity_SpaceCenter_1F_Text_SecondSignalReminder:
	.string "2つめの　しんごうは　いまも\n"
	.string "うみの　むこうで　ないている\p"
	.string "ミナモの　みなとの　ふねに\n"
	.string "{STR_VAR_1}で　のれるよ\p"
	.string "ちずに　ない　しま……\n"
	.string "そして　うちゅうからの　こえ$"
#else
MossdeepCity_SpaceCenter_1F_Text_SecondSignalReminder:
	.string "The second signal still pulses, out\n"
	.string "at sea.\p"
	.string "The ferry at LILYCOVE HARBOR\n"
	.string "honors your {STR_VAR_1}.\p"
	.string "An island that appears on no chart…\n"
	.string "and a voice from the void.$"
#endif

MossdeepCity_SpaceCenter_1F_Text_DidPokemonComeFromSpace:
	.string "Some people claim that POKéMON came\n"
	.string "from space. Could it be true?$"

MossdeepCity_SpaceCenter_1F_Text_AquaShouldBeatMagma:
	.string "TEAM AQUA should take care of\n"
	.string "TEAM MAGMA!\p"
	.string "But if they did that, TEAM AQUA will\n"
	.string "become bold and brazen, won't they?$"

MossdeepCity_SpaceCenter_1F_Text_RocketsBoggleMyMind:
	.string "A giant chunk of metal bursts through\n"
	.string "the skies and flies into space…\p"
	.string "It boggles my mind!$"

MossdeepCity_SpaceCenter_1F_Text_MagmaWantsToSpoilMyDream:
	.string "A giant chunk of metal bursts through\n"
	.string "the skies and flies into space…\p"
	.string "But TEAM MAGMA wants to spoil\n"
	.string "that dream of mine!\p"
	.string "I'm not having any of that!$"

MossdeepCity_SpaceCenter_1F_Text_StevenMagmaCantBeAllowedToTakeFuel:
	.string "STEVEN: {PLAYER}{KUN}, have you read that\n"
	.string "proclamation already?\p"
	.string "TEAM MAGMA is coming after the rocket\n"
	.string "fuel on this island.\p"
	.string "I don't know what they'd need it for,\n"
	.string "but they can't be allowed to take it.\p"
	.string "I'll keep an eye on things for\n"
	.string "a while longer.\p"
	.string "In the meantime, why don't you go\n"
	.string "check out the town?$"

MossdeepCity_SpaceCenter_1F_Text_Grunt3Intro:
	.string "As promised, we've come for\n"
	.string "the rocket fuel!$"

MossdeepCity_SpaceCenter_1F_Text_Grunt3Defeat:
	.string "Ran out of fuel…$"

MossdeepCity_SpaceCenter_1F_Text_Grunt3PostBattle:
	.string "Don't think you're on a roll just\n"
	.string "because you've beaten me!$"

MossdeepCity_SpaceCenter_1F_Text_Grunt1Intro:
	.string "We gave you fair warning!\n"
	.string "There's nothing sneaky about us!$"

MossdeepCity_SpaceCenter_1F_Text_Grunt1Defeat:
	.string "Grrr…\n"
	.string "We should've used sneaky treachery…$"

MossdeepCity_SpaceCenter_1F_Text_Grunt1PostBattle:
	.string "Okay, I get it already! The next time,\n"
	.string "we'll come unannounced.$"

MossdeepCity_SpaceCenter_1F_Text_Grunt4Intro:
	.string "The rocket fuel the SPACE CENTER has\n"
	.string "in storage--that's what we're after.\p"
	.string "We mean to take every last bit of it!$"

MossdeepCity_SpaceCenter_1F_Text_Grunt4Defeat:
	.string "Please, can you spare some fuel?\n"
	.string "Even a chintzy cup will do!$"

MossdeepCity_SpaceCenter_1F_Text_Grunt4PostBattle:
	.string "What are we going to do with\n"
	.string "the rocket fuel?\p"
	.string "How would I know?\n"
	.string "Ask our leader upstairs!$"

MossdeepCity_SpaceCenter_1F_Text_Grunt2Intro:
	.string "Our leader said no one, but no one,\n"
	.string "gets past me!$"

MossdeepCity_SpaceCenter_1F_Text_Grunt2Defeat:
	.string "Ack! Ack! Aaack!$"

MossdeepCity_SpaceCenter_1F_Text_Grunt2PostBattle:
	.string "Please, tell our leader that\n"
	.string "I never abandoned my post.\l"
	.string "That I stayed to the bitter end…$"

MossdeepCity_SpaceCenter_1F_Text_MagmaIntentToStealNotice:
	.string "This is…\n"
	.string "An intent-to-steal notice?\p"
	.string "“To the staff of the SPACE CENTER:\n"
	.string "How are you? We are doing fine.\p"
	.string "“We will soon visit you to take your\n"
	.string "rocket fuel.\p"
	.string "“Please don't try to stop us.\n"
	.string "We will take the fuel no matter what.\p"
	.string "“Let there be more land!\n"
	.string "                                          TEAM MAGMA”$"
