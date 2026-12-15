Route119_WeatherInstitute_2F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, Route119_WeatherInstitute_2F_OnTransition
	.byte 0

Route119_WeatherInstitute_2F_OnTransition:
	call_if_eq VAR_WEATHER_INSTITUTE_STATE, 0, Route119_WeatherInstitute_2F_EventScript_SetScientistPosAquaHere
	call_if_eq VAR_WEATHER_INSTITUTE_STATE, 1, Route119_WeatherInstitute_2F_EventScript_SetScientistPosAquaGone
	call_if_set FLAG_SYS_GAME_CLEAR, Route119_WeatherInstitute_2F_EventScript_SetScientistPosGameClear
	end

Route119_WeatherInstitute_2F_EventScript_SetScientistPosAquaHere::
	setobjectxyperm LOCALID_WEATHER_INSTITUTE_2F_SCIENTIST, 1, 6
	setobjectmovementtype LOCALID_WEATHER_INSTITUTE_2F_SCIENTIST, MOVEMENT_TYPE_FACE_RIGHT
	return

Route119_WeatherInstitute_2F_EventScript_SetScientistPosAquaGone::
	setobjectxyperm LOCALID_WEATHER_INSTITUTE_2F_SCIENTIST, 4, 6
	setobjectmovementtype LOCALID_WEATHER_INSTITUTE_2F_SCIENTIST, MOVEMENT_TYPE_FACE_RIGHT
	return

Route119_WeatherInstitute_2F_EventScript_SetScientistPosGameClear::
	setobjectxyperm LOCALID_WEATHER_INSTITUTE_2F_SCIENTIST, 2, 2
	setobjectmovementtype LOCALID_WEATHER_INSTITUTE_2F_SCIENTIST, MOVEMENT_TYPE_FACE_UP
	return

Route119_WeatherInstitute_2F_EventScript_Grunt5::
	trainerbattle_single TRAINER_GRUNT_WEATHER_INST_5, Route119_WeatherInstitute_2F_Text_Grunt5Intro, Route119_WeatherInstitute_2F_Text_Grunt5Defeat
	msgbox Route119_WeatherInstitute_2F_Text_Grunt5PostBattle, MSGBOX_AUTOCLOSE
	end

Route119_WeatherInstitute_2F_EventScript_Grunt2::
	trainerbattle_single TRAINER_GRUNT_WEATHER_INST_2, Route119_WeatherInstitute_2F_Text_Grunt2Intro, Route119_WeatherInstitute_2F_Text_Grunt2Defeat
	msgbox Route119_WeatherInstitute_2F_Text_Grunt2PostBattle, MSGBOX_AUTOCLOSE
	end

Route119_WeatherInstitute_2F_EventScript_Grunt3::
	trainerbattle_single TRAINER_GRUNT_WEATHER_INST_3, Route119_WeatherInstitute_2F_Text_Grunt3Intro, Route119_WeatherInstitute_2F_Text_Grunt3Defeat
	msgbox Route119_WeatherInstitute_2F_Text_Grunt3PostBattle, MSGBOX_AUTOCLOSE
	end

Route119_WeatherInstitute_2F_EventScript_Shelly::
	trainerbattle_single TRAINER_SHELLY_WEATHER_INSTITUTE, Route119_WeatherInstitute_2F_Text_ShellyIntro, Route119_WeatherInstitute_2F_Text_ShellyDefeat, Route119_WeatherInstitute_2F_EventScript_ShellyDefeated
	msgbox Route119_WeatherInstitute_2F_Text_ShellyPostBattle, MSGBOX_AUTOCLOSE
	end

Route119_WeatherInstitute_2F_EventScript_ShellyDefeated::
	msgbox Route119_WeatherInstitute_2F_Text_ShellyPostBattle, MSGBOX_DEFAULT
	closemessage
	addobject LOCALID_WEATHER_INSTITUTE_2F_GRUNT_3
	applymovement LOCALID_WEATHER_INSTITUTE_2F_GRUNT_3, Route119_WeatherInstitute_2F_Movement_GruntApproachShelly
	applymovement LOCALID_PLAYER, Route119_WeatherInstitute_2F_Movement_ShovePlayerOutOfWay
	waitmovement 0
	msgbox Route119_WeatherInstitute_2F_Text_TeamMagmaJustPassedBy, MSGBOX_DEFAULT
	closemessage
	playse SE_PIN
	applymovement LOCALID_WEATHER_INSTITUTE_2F_SHELLY, Common_Movement_ExclamationMark
	waitmovement 0
	applymovement LOCALID_WEATHER_INSTITUTE_2F_SHELLY, Common_Movement_Delay48
	waitmovement 0
	msgbox Route119_WeatherInstitute_2F_Text_WeHaveToHurryToMtPyre, MSGBOX_DEFAULT
	closemessage
	setvar VAR_WEATHER_INSTITUTE_STATE, 1
	clearflag FLAG_HIDE_WEATHER_INSTITUTE_2F_WORKERS
	fadedefaultbgm
	fadescreen FADE_TO_BLACK
	setflag FLAG_HIDE_ROUTE_119_TEAM_AQUA
	setflag FLAG_HIDE_WEATHER_INSTITUTE_2F_AQUA_GRUNT_M
	removeobject LOCALID_WEATHER_INSTITUTE_2F_GRUNT_1
	removeobject LOCALID_WEATHER_INSTITUTE_2F_GRUNT_2
	removeobject LOCALID_WEATHER_INSTITUTE_2F_SHELLY
	removeobject LOCALID_WEATHER_INSTITUTE_2F_GRUNT_4
	removeobject LOCALID_WEATHER_INSTITUTE_2F_GRUNT_3
	applymovement LOCALID_PLAYER, Route119_WeatherInstitute_2F_Movement_PlayerReturnToPosition
	waitmovement 0
	fadescreen FADE_FROM_BLACK
	applymovement LOCALID_WEATHER_INSTITUTE_2F_SCIENTIST, Route119_WeatherInstitute_2F_Movement_ScientistApproachPlayer
	waitmovement 0
	copyobjectxytoperm LOCALID_WEATHER_INSTITUTE_2F_SCIENTIST
	goto Route119_WeatherInstitute_2F_EventScript_ReceiveCastform
	end

Route119_WeatherInstitute_2F_EventScript_ReceiveCastform::
	msgbox Route119_WeatherInstitute_2F_Text_ThanksPleaseTakePokemon, MSGBOX_DEFAULT
	setvar VAR_TEMP_TRANSFERRED_SPECIES, SPECIES_CASTFORM
	givemon SPECIES_CASTFORM, 25, ITEM_MYSTIC_WATER
	goto_if_eq VAR_RESULT, MON_GIVEN_TO_PARTY, Route119_WeatherInstitute_2F_EventScript_ReceiveCastformParty
	goto_if_eq VAR_RESULT, MON_GIVEN_TO_PC, Route119_WeatherInstitute_2F_EventScript_ReceiveCastformPC
	goto Common_EventScript_NoMoreRoomForPokemon
	end

Route119_WeatherInstitute_2F_EventScript_ReceiveCastformParty::
	call Route119_WeatherInstitute_2F_EventScript_ReceivedCastformFanfare
	msgbox gText_NicknameThisPokemon, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, Route119_WeatherInstitute_2F_EventScript_ExplainCastform
	call Common_EventScript_GetGiftMonPartySlot
	call Common_EventScript_NameReceivedPartyMon
	goto Route119_WeatherInstitute_2F_EventScript_ExplainCastform
	end

Route119_WeatherInstitute_2F_EventScript_ReceiveCastformPC::
	call Route119_WeatherInstitute_2F_EventScript_ReceivedCastformFanfare
	msgbox gText_NicknameThisPokemon, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, Route119_WeatherInstitute_2F_EventScript_SendCastformToPC
	call Common_EventScript_NameReceivedBoxMon
	goto Route119_WeatherInstitute_2F_EventScript_SendCastformToPC
	end

Route119_WeatherInstitute_2F_EventScript_SendCastformToPC::
	call Common_EventScript_TransferredToPC
	goto Route119_WeatherInstitute_2F_EventScript_ExplainCastform
	end

Route119_WeatherInstitute_2F_EventScript_ReceivedCastformFanfare::
	playfanfare MUS_OBTAIN_ITEM
	message Route119_WeatherInstitute_2F_Text_PlayerReceivedCastform
	waitmessage
	waitfanfare
	bufferspeciesname STR_VAR_1, SPECIES_CASTFORM
	return

Route119_WeatherInstitute_2F_EventScript_ExplainCastform::
	msgbox Route119_WeatherInstitute_2F_Text_PokemonChangesWithWeather, MSGBOX_DEFAULT
	setflag FLAG_RECEIVED_CASTFORM
	release
	end

Route119_WeatherInstitute_2F_EventScript_ScientistMentionWeather::
	goto_if_set FLAG_SYS_GAME_CLEAR, Route119_WeatherInstitute_2F_EventScript_TryStartAbnormalWeather
	msgbox Route119_WeatherInstitute_2F_Text_ChangingWeatherRidiculous, MSGBOX_DEFAULT
	release
	end

Route119_WeatherInstitute_2F_EventScript_TryStartAbnormalWeather::
	setvar VAR_0x8004, 0
	call_if_set FLAG_DEFEATED_KYOGRE, Route119_WeatherInstitute_2F_EventScript_LegendaryDefeated
	call_if_set FLAG_DEFEATED_GROUDON, Route119_WeatherInstitute_2F_EventScript_LegendaryDefeated
	goto_if_eq VAR_0x8004, 2, Route119_WeatherInstitute_2F_EventScript_NoAbnormalWeather  /* Both defeated*/
	call_if_unset FLAG_TEMP_2, Route119_WeatherInstitute_2F_EventScript_CreateAbnormalWeather
	specialvar VAR_RESULT, GetAbnormalWeatherMapNameAndType
	goto_if_eq VAR_RESULT, 1, Route119_WeatherInstitute_2F_EventScript_KyogreWeather
	msgbox Route119_WeatherInstitute_2F_Text_GroudonWeather, MSGBOX_DEFAULT
	release
	end

Route119_WeatherInstitute_2F_EventScript_KyogreWeather::
	msgbox Route119_WeatherInstitute_2F_Text_KyogreWeather, MSGBOX_DEFAULT
	release
	end

Route119_WeatherInstitute_2F_EventScript_CreateAbnormalWeather::
	special CreateAbnormalWeatherEvent
	setflag FLAG_TEMP_2
	return

Route119_WeatherInstitute_2F_EventScript_LegendaryDefeated::
	addvar VAR_0x8004, 1
	return

@ After the League, once GROUDON and KYOGRE no longer stir the weather, one
@ reading is left that he cannot explain. With GROUDON, KYOGRE and RAYQUAZA
@ in the party (caught, or traded in) the readings answer them: NAVEL ROCK,
@ and the MYSTIC TICKET to sail there; without them, the hint. After the
@ ticket, his own line again.
Route119_WeatherInstitute_2F_EventScript_CheckWeatherTrio::
	setvar VAR_RESULT, FALSE
	goto_if_set FLAG_MYSTIC_TICKET_GIVEN, Common_EventScript_NopReturn
	setvar VAR_0x8004, SPECIES_GROUDON
	specialvar VAR_RESULT, CheckSpeciesInParty
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_NopReturn
	setvar VAR_0x8004, SPECIES_KYOGRE
	specialvar VAR_RESULT, CheckSpeciesInParty
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_NopReturn
	setvar VAR_0x8004, SPECIES_RAYQUAZA
	specialvar VAR_RESULT, CheckSpeciesInParty
	return

Route119_WeatherInstitute_2F_EventScript_ReadingsAnswer::
	playmoncry SPECIES_GROUDON, CRY_MODE_NORMAL
	waitmoncry
	playmoncry SPECIES_KYOGRE, CRY_MODE_NORMAL
	waitmoncry
	playmoncry SPECIES_RAYQUAZA, CRY_MODE_NORMAL
	waitmoncry
	msgbox Route119_WeatherInstitute_2F_Text_ReadingsAnswer, MSGBOX_DEFAULT
	giveitem ITEM_MYSTIC_TICKET
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
Route119_WeatherInstitute_2F_EventScript_RecognizeMysticTicket::
	setflag FLAG_ENABLE_SHIP_NAVEL_ROCK
	setflag FLAG_MYSTIC_TICKET_GIVEN
	release
	end

Route119_WeatherInstitute_2F_EventScript_NoAbnormalWeather::
	goto_if_set FLAG_MYSTIC_TICKET_GIVEN, Route119_WeatherInstitute_2F_EventScript_NoAbnormalWeatherAtAll
	goto_if_set FLAG_ENABLE_SHIP_NAVEL_ROCK, Route119_WeatherInstitute_2F_EventScript_NoAbnormalWeatherAtAll
	checkitem ITEM_MYSTIC_TICKET
	goto_if_eq VAR_RESULT, TRUE, Route119_WeatherInstitute_2F_EventScript_RecognizeMysticTicket
	checkpcitem ITEM_MYSTIC_TICKET
	goto_if_eq VAR_RESULT, TRUE, Route119_WeatherInstitute_2F_EventScript_RecognizeMysticTicket
	call Route119_WeatherInstitute_2F_EventScript_CheckWeatherTrio
	goto_if_eq VAR_RESULT, TRUE, Route119_WeatherInstitute_2F_EventScript_ReadingsAnswer
Route119_WeatherInstitute_2F_EventScript_StrangeReading::
	msgbox Route119_WeatherInstitute_2F_Text_StrangeReading, MSGBOX_DEFAULT
	release
	end

Route119_WeatherInstitute_2F_EventScript_NoAbnormalWeatherAtAll::
	msgbox Route119_WeatherInstitute_2F_Text_NoAbnormalWeather, MSGBOX_DEFAULT
	release
	end

Route119_WeatherInstitute_2F_Movement_GruntApproachShelly:
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	step_end

Route119_WeatherInstitute_2F_Movement_ShovePlayerOutOfWay:
	delay_16
	delay_16
	delay_16
	delay_16
	delay_16
	ride_water_current_up
	walk_in_place_faster_down
	step_end

Route119_WeatherInstitute_2F_Movement_PlayerReturnToPosition:
	slide_down
	walk_in_place_faster_left
	step_end

Route119_WeatherInstitute_2F_Movement_ScientistApproachPlayer:
	walk_right
	walk_right
	walk_right
	step_end

Route119_WeatherInstitute_2F_EventScript_WeatherScientist::
	lock
	faceplayer
	goto_if_set FLAG_RECEIVED_CASTFORM, Route119_WeatherInstitute_2F_EventScript_ScientistMentionWeather
	goto Route119_WeatherInstitute_2F_EventScript_ReceiveCastform
	end

Route119_WeatherInstitute_2F_Text_Grunt2Intro:
	.string "The INSTITUTE created a type of\n"
	.string "POKéMON that has something to do with\l"
	.string "the weather. We're here to take them!$"

Route119_WeatherInstitute_2F_Text_Grunt2Defeat:
	.string "Our plan's being spoiled by a kid?$"

Route119_WeatherInstitute_2F_Text_Grunt2PostBattle:
	.string "If the POKéMON they made here can\n"
	.string "control the weather freely, then we of\l"
	.string "TEAM AQUA definitely need it!$"

Route119_WeatherInstitute_2F_Text_Grunt3Intro:
	.string "We're TEAM AQUA!\n"
	.string "We appear wherever anything rare is\l"
	.string "found!$"

Route119_WeatherInstitute_2F_Text_Grunt3Defeat:
	.string "You got me!$"

Route119_WeatherInstitute_2F_Text_Grunt3PostBattle:
	.string "You don't have any idea what we of\n"
	.string "TEAM AQUA are working towards!\l"
	.string "You stay out of our way!$"

Route119_WeatherInstitute_2F_Text_Grunt5Intro:
	.string "Don't tell me you're looking for that\n"
	.string "weather POKéMON, too?\p"
	.string "That's a no-no!\n"
	.string "We were here to get it first!$"

Route119_WeatherInstitute_2F_Text_Grunt5Defeat:
	.string "Oh, will you look at my POKéMON?$"

Route119_WeatherInstitute_2F_Text_Grunt5PostBattle:
	.string "Humph, so what?\n"
	.string "What we want…\p"
	.string "What we really want isn't here…\n"
	.string "Ihihihihi…$"

Route119_WeatherInstitute_2F_Text_ShellyIntro:
	.string "Ahahahaha!\p"
	.string "You're going to meddle in TEAM AQUA's\n"
	.string "affairs?\p"
	.string "You're either absolutely fearless,\n"
	.string "simply ignorant, or both!\p"
	.string "You're so cute, you're disgusting!\n"
	.string "I'll put you down, kiddy!$"

Route119_WeatherInstitute_2F_Text_ShellyDefeat:
	.string "Ahahahaha!\n"
	.string "You're disgustingly strong!$"

Route119_WeatherInstitute_2F_Text_ShellyPostBattle:
	.string "It's bad enough to have TEAM MAGMA\n"
	.string "blunder about, but now there's you!\p"
	.string "What makes you want to sniff around\n"
	.string "in our business, anyway?$"

Route119_WeatherInstitute_2F_Text_TeamMagmaJustPassedBy:
	.string "We have a situation here!\p"
	.string "A TEAM MAGMA mob just passed\n"
	.string "the WEATHER INSTITUTE.\p"
	.string "They appear to be headed for\n"
	.string "MT. PYRE!$"

Route119_WeatherInstitute_2F_Text_WeHaveToHurryToMtPyre:
	.string "What?!\p"
	.string "We can't waste any more time here!\n"
	.string "We have to hurry to MT. PYRE, too!\p"
	.string "Ahahahaha!\n"
	.string "TEAM MAGMA, just you wait!$"

Route119_WeatherInstitute_2F_Text_ThanksPleaseTakePokemon:
	.string "Thanks!\n"
	.string "Thanks to you, we're safe!\p"
	.string "It might be an odd way of thanking you,\n"
	.string "but take this POKéMON.$"

/* Unused*/
Route119_WeatherInstitute_2F_Text_NoRoomForPokemon:
	.string "Hm? You don't seem to have any room\n"
	.string "for this POKéMON.$"

Route119_WeatherInstitute_2F_Text_PlayerReceivedCastform:
	.string "{PLAYER} received CASTFORM!$"

Route119_WeatherInstitute_2F_Text_PokemonChangesWithWeather:
	.string "That POKéMON changes shape according\n"
	.string "to the weather conditions.\p"
	.string "There're plenty of them in the\n"
	.string "INSTITUTE--go ahead and take it.$"

Route119_WeatherInstitute_2F_Text_ChangingWeatherRidiculous:
	.string "I've been researching rain for many\n"
	.string "years, but it's ridiculous to think that\l"
	.string "humans can freely change the weather.$"

Route119_WeatherInstitute_2F_Text_GroudonWeather:
	.string "I track weather patterns over\n"
	.string "the HOENN region.\p"
	.string "Presently, a drought has been recorded\n"
	.string "in {STR_VAR_1}.\p"
	.string "Could that mean, somewhere near\n"
	.string "{STR_VAR_1}…$"

Route119_WeatherInstitute_2F_Text_KyogreWeather:
	.string "I track weather patterns over\n"
	.string "the HOENN region.\p"
	.string "Presently, heavy rainfall has been\n"
	.string "recorded over {STR_VAR_1}.\p"
	.string "Could that mean, somewhere near\n"
	.string "{STR_VAR_1}…$"

Route119_WeatherInstitute_2F_Text_NoAbnormalWeather:
	.string "Abnormal weather conditions are\n"
	.string "no longer being reported.\p"
	.string "The occasional rainfall is a blessing,\n"
	.string "really.$"


#if GAME_LANGUAGE == LANGUAGE_SPANISH
Route119_WeatherInstitute_2F_Text_StrangeReading:
	.string "Ya no se registran condiciones\n"
	.string "meteorológicas anómalas.\p"
	.string "Salvo una medición que no sé\n"
	.string "explicar…\p"
	.string "Mar adentro, una tormenta plateada\n"
	.string "que sube y baja, y un arcoíris\l"
	.string "que nunca se desvanece.\p"
	.string "Dicen que GROUDON, KYOGRE y\n"
	.string "RAYQUAZA dieron forma a la tierra,\l"
	.string "el mar y el cielo de HOENN.\p"
	.string "Si alguien trajera aquí a los\n"
	.string "tres juntos…\p"
	.string "¿Responderían las mediciones?$"
#elif GAME_LANGUAGE == LANGUAGE_FRENCH
Route119_WeatherInstitute_2F_Text_StrangeReading:
	.string "On ne signale plus de conditions\n"
	.string "météo anormales.\p"
	.string "Sauf une mesure que je ne\n"
	.string "m'explique pas…\p"
	.string "Au large, une tempête argentée qui\n"
	.string "monte et retombe, et un arc-en-ciel\l"
	.string "qui ne s'efface jamais.\p"
	.string "On dit que GROUDON, KYOGRE et\n"
	.string "RAYQUAZA ont façonné la terre,\l"
	.string "la mer et le ciel de HOENN.\p"
	.string "Si un jour on les amenait ici\n"
	.string "tous les trois…\p"
	.string "Les mesures répondraient-elles?$"
#elif GAME_LANGUAGE == LANGUAGE_ITALIAN
Route119_WeatherInstitute_2F_Text_StrangeReading:
	.string "Non si segnalano più condizioni\n"
	.string "meteo anomale.\p"
	.string "Tranne una rilevazione che non\n"
	.string "so spiegare…\p"
	.string "Al largo, una tempesta argentea\n"
	.string "che sale e scende, e un arcobaleno\l"
	.string "che non svanisce mai.\p"
	.string "Si dice che GROUDON, KYOGRE e\n"
	.string "RAYQUAZA abbiano plasmato terra,\l"
	.string "mare e cielo di HOENN.\p"
	.string "Se qualcuno li portasse qui\n"
	.string "tutti e tre insieme…\p"
	.string "Le rilevazioni risponderebbero?$"
#elif GAME_LANGUAGE == LANGUAGE_GERMAN
Route119_WeatherInstitute_2F_Text_StrangeReading:
	.string "Es werden keine ungewöhnlichen\n"
	.string "Wetterlagen mehr gemeldet.\p"
	.string "Bis auf einen Messwert, den ich\n"
	.string "mir nicht erklären kann…\p"
	.string "Weit draußen auf dem Meer ein\n"
	.string "silberner Sturm, der steigt und\l"
	.string "fällt, und ein Regenbogen, der\l"
	.string "nie verblasst.\p"
	.string "Man sagt, GROUDON, KYOGRE und\n"
	.string "RAYQUAZA formten Land, Meer und\l"
	.string "Himmel von HOENN.\p"
	.string "Wenn man die drei je zusammen\n"
	.string "hierherbrächte…\p"
	.string "Würden die Messwerte antworten?$"
#elif GAME_LANGUAGE == LANGUAGE_JAPANESE
Route119_WeatherInstitute_2F_Text_StrangeReading:
	.string "いじょうきしょうの　ほうこくは\n"
	.string "もう　なくなったよ\p"
	.string "ただ　ひとつだけ　せつめいの\n"
	.string "つかない　データが　あるんだ……\p"
	.string "はるか　おきで　ぎんいろの　あらしが\n"
	.string "おこっては　しずまり\l"
	.string "きえない　にじが　かかっている\p"
	.string "グラードン　カイオーガ　レックウザが\n"
	.string "ホウエンの　だいちと　うみと　そらを\l"
	.string "つくったと　いわれている\p"
	.string "もし　その　3びきが　そろって\n"
	.string "ここに　きたら……\p"
	.string "データは　こたえて　くれるかな？$"
#else
Route119_WeatherInstitute_2F_Text_StrangeReading:
	.string "Abnormal weather conditions are\n"
	.string "no longer being reported.\p"
	.string "Except for one reading I can't\n"
	.string "explain…\p"
	.string "Far out at sea, a silvery storm\n"
	.string "that rises and falls, and a\l"
	.string "rainbow that never fades.\p"
	.string "They say GROUDON, KYOGRE and\n"
	.string "RAYQUAZA shaped HOENN's land,\l"
	.string "sea and sky.\p"
	.string "If the three were ever brought\n"
	.string "here together…\p"
	.string "Would the readings answer?$"
#endif

#if GAME_LANGUAGE == LANGUAGE_SPANISH
Route119_WeatherInstitute_2F_Text_ReadingsAnswer:
	.string "¡¿Q-qué?! Las mediciones…\n"
	.string "¡Responden a tus POKéMON!\p"
	.string "La tormenta plateada y el arcoíris…\n"
	.string "Están sobre la misma roca, mar\l"
	.string "adentro: ¡la ROCA OMBLIGO!\p"
	.string "Quizá este objeto te ayude a\n"
	.string "llegar hasta allí.$"
#elif GAME_LANGUAGE == LANGUAGE_FRENCH
Route119_WeatherInstitute_2F_Text_ReadingsAnswer:
	.string "Qu-quoi?! Les mesures…\n"
	.string "Elles répondent à vos POKéMON!\p"
	.string "La tempête argentée et l'arc-en-ciel…\n"
	.string "Ils sont au-dessus du même rocher,\l"
	.string "au large: le ROC NOMBRI!\p"
	.string "Cet objet vous aidera peut-être\n"
	.string "à l'atteindre.$"
#elif GAME_LANGUAGE == LANGUAGE_ITALIAN
Route119_WeatherInstitute_2F_Text_ReadingsAnswer:
	.string "C-cosa?! Le rilevazioni…\n"
	.string "Rispondono ai tuoi POKéMON!\p"
	.string "La tempesta argentea e l'arcobaleno…\n"
	.string "Sono sopra lo stesso scoglio, al\l"
	.string "largo: il MONTE CORDONE!\p"
	.string "Forse questo strumento ti aiuterà\n"
	.string "a raggiungerlo.$"
#elif GAME_LANGUAGE == LANGUAGE_GERMAN
Route119_WeatherInstitute_2F_Text_ReadingsAnswer:
	.string "W-was?! Die Messwerte…\n"
	.string "Sie antworten deinen POKéMON!\p"
	.string "Der silberne Sturm und der\n"
	.string "Regenbogen… Sie stehen über dem\l"
	.string "gleichen Felsen im Meer: NABELFELS!\p"
	.string "Vielleicht hilft dir dieses Item,\n"
	.string "dorthin zu gelangen.$"
#elif GAME_LANGUAGE == LANGUAGE_JAPANESE
Route119_WeatherInstitute_2F_Text_ReadingsAnswer:
	.string "な……　なんだって！？\n"
	.string "データが　きみの　ポケモンに\l"
	.string "こたえている！\p"
	.string "ぎんいろの　あらしと　にじは……\n"
	.string "はるか　おきの　おなじ　いわの\l"
	.string "うえに　ある！　へそのいわだ！\p"
	.string "この　どうぐが　あれば\n"
	.string "たどりつける　かも　しれない$"
#else
Route119_WeatherInstitute_2F_Text_ReadingsAnswer:
	.string "Wh-what?! The readings…\n"
	.string "They're answering your POKéMON!\p"
	.string "The silver storm and the rainbow…\n"
	.string "They're over the same rock,\l"
	.string "far out at sea: NAVEL ROCK.\p"
	.string "Perhaps this item may help you\n"
	.string "reach it.$"
#endif
