MeteorFalls_StevensCave_MapScripts::
	.byte 0

MeteorFalls_StevensCave_EventScript_Steven::
	lock
	goto_if_set FLAG_DEFEATED_METEOR_FALLS_STEVEN, MeteorFalls_StevensCave_EventScript_Defeated
	waitse
	playse SE_PIN
	applymovement LOCALID_METEOR_FALLS_STEVEN, Common_Movement_ExclamationMark
	waitmovement 0
	applymovement LOCALID_METEOR_FALLS_STEVEN, Common_Movement_Delay48
	waitmovement 0
	applymovement LOCALID_METEOR_FALLS_STEVEN, Common_Movement_FacePlayer
	waitmovement 0
	msgbox MeteorFalls_StevensCave_Text_ShouldKnowHowGoodIAmExpectWorst, MSGBOX_DEFAULT
	trainerbattle_no_intro TRAINER_STEVEN, MeteorFalls_StevensCave_Text_StevenDefeat
	msgbox MeteorFalls_StevensCave_Text_MyPredictionCameTrue, MSGBOX_DEFAULT
	setflag FLAG_DEFEATED_METEOR_FALLS_STEVEN
	call_if_set FLAG_JIRACHI_QUEST_STARTED, MeteorFalls_StevensCave_EventScript_CosmicHint
	release
	end

MeteorFalls_StevensCave_EventScript_Defeated::
	applymovement LOCALID_METEOR_FALLS_STEVEN, Common_Movement_FacePlayer
	waitmovement 0
	msgbox MeteorFalls_StevensCave_Text_MyPredictionCameTrue, MSGBOX_DEFAULT
	call_if_set FLAG_JIRACHI_QUEST_STARTED, MeteorFalls_StevensCave_EventScript_CosmicHint
	release
	end

@ The Space Center's signal (the Jirachi track): after his own lines, until
@ the door opens; he is gone from the cave after that.
MeteorFalls_StevensCave_EventScript_CosmicHint:
	buffermovename STR_VAR_1, MOVE_COSMIC_POWER
	msgbox MeteorFalls_StevensCave_Text_CosmicHint, MSGBOX_DEFAULT
	return

MeteorFalls_StevensCave_Text_ShouldKnowHowGoodIAmExpectWorst:
	.string "STEVEN: Oh, wow, {PLAYER}{KUN}.\n"
	.string "I'm amazed you knew where to find me.\p"
	.string "Do you, uh…maybe think of me as\n"
	.string "just a rock maniac?\p"
	.string "No, that can't be right.\p"
	.string "We battled alongside each other at\n"
	.string "the SOOTOPOLIS SPACE CENTER.\p"
	.string "You should have a very good idea\n"
	.string "about how good I am.\p"
	.string "Okay, {PLAYER}{KUN}, if you're going to mount\n"
	.string "a serious challenge, expect the worst!$"

MeteorFalls_StevensCave_Text_StevenDefeat:
	.string "You…\n"
	.string "I had no idea you'd become so strong…$"

MeteorFalls_StevensCave_Text_MyPredictionCameTrue:
	.string "STEVEN: Come to think of it, ever since\n"
	.string "our paths first crossed in GRANITE\l"
	.string "CAVE in DEWFORD, I had this feeling.\p"
	.string "I thought that you would eventually\n"
	.string "become the CHAMPION.\p"
	.string "My predictions usually come true.\p"
	.string "And where will you go from here?\p"
	.string "… … … … … …\n"
	.string "… … … … … …\p"
	.string "Fufufu, even I couldn't tell you that.$"


#if GAME_LANGUAGE == LANGUAGE_SPANISH
MeteorFalls_StevensCave_Text_CosmicHint:
	.string "MÁXIMO: Ah, sí. Quizá también lo\n"
	.string "hayas oído.\p"
	.string "El CENTRO ESPACIAL capta una débil\n"
	.string "señal en lo más hondo de la cascada.\p"
	.string "La he analizado. No es simple\n"
	.string "geología. Crece y mengua como\l"
	.string "{STR_VAR_1}, el movimiento que\n"
	.string "toma su fuerza del espacio.\p"
	.string "Abajo, donde viven los BAGON, hay\n"
	.string "unas marcas en la pared…\l"
	.string "El sol y la luna.\p"
	.string "De día, por estas cuevas flotan\n"
	.string "SOLROCK. De noche, LUNATONE.\p"
	.string "Lo que podría desear una piedra…\n"
	.string "Ni yo sabría decírtelo.$"
#elif GAME_LANGUAGE == LANGUAGE_FRENCH
MeteorFalls_StevensCave_Text_CosmicHint:
	.string "PIERRE: Ah, oui. Vous l'avez peut-\n"
	.string "être entendu, vous aussi.\p"
	.string "Le CENTRE SPATIAL capte un faible\n"
	.string "signal au fond de ces cascades.\p"
	.string "Je l'ai analysé. Ce n'est pas de la\n"
	.string "simple géologie. Il va et vient\l"
	.string "comme {STR_VAR_1}, la capacité\n"
	.string "qui puise sa force dans l'espace.\p"
	.string "En bas, là où vivent les DRABY, il y\n"
	.string "a des marques sur la paroi…\l"
	.string "Le soleil et la lune.\p"
	.string "Le jour, des SOLAROC flottent dans\n"
	.string "ces grottes. La nuit, des SÉLÉROC.\p"
	.string "Ce qu'une pierre peut souhaiter…\n"
	.string "Même moi, je ne saurais le dire.$"
#elif GAME_LANGUAGE == LANGUAGE_ITALIAN
MeteorFalls_StevensCave_Text_CosmicHint:
	.string "ROCCO: Ah, sì. Forse l'hai sentito\n"
	.string "anche tu.\p"
	.string "Il CENTRO SPAZIALE rileva un debole\n"
	.string "segnale dal fondo di queste cascate.\p"
	.string "L'ho analizzato. Non è semplice\n"
	.string "geologia. Cresce e cala come\l"
	.string "{STR_VAR_1}, la mossa che trae\n"
	.string "forza dallo spazio stesso.\p"
	.string "Laggiù, dove vivono i BAGON, ci sono\n"
	.string "dei segni sulla parete…\l"
	.string "Il sole e la luna.\p"
	.string "Di giorno, in queste grotte vagano\n"
	.string "i SOLROCK. Di notte, i LUNATONE.\p"
	.string "Cosa possa desiderare una pietra…\n"
	.string "Neanche io saprei dirtelo.$"
#elif GAME_LANGUAGE == LANGUAGE_GERMAN
MeteorFalls_StevensCave_Text_CosmicHint:
	.string "TROY: Ach ja. Vielleicht hast du es\n"
	.string "auch schon gehört.\p"
	.string "Das RAUMFAHRTZENTRUM empfängt ein\n"
	.string "schwaches Signal tief aus den Fällen.\p"
	.string "Ich habe es untersucht. Es ist keine\n"
	.string "bloße Geologie. Es schwillt an und\l"
	.string "ab wie {STR_VAR_1}, die Attacke,\n"
	.string "die ihre Kraft aus dem All zieht.\p"
	.string "Unten, wo die KINDWURM leben, gibt\n"
	.string "es Zeichen an der Wand…\l"
	.string "Die Sonne und der Mond.\p"
	.string "Tagsüber schweben SONNFEL durch\n"
	.string "diese Höhlen. Nachts LUNASTEIN.\p"
	.string "Was sich ein Stein wohl wünscht…\n"
	.string "Selbst ich kann es dir nicht sagen.$"
#elif GAME_LANGUAGE == LANGUAGE_JAPANESE
MeteorFalls_StevensCave_Text_CosmicHint:
	.string "ダイゴ“ああ　そうだ\n"
	.string "きみも　きいて　いるかも　しれないね\p"
	.string "うちゅうセンターが　この　たきの\n"
	.string "おくから　かすかな　しんごうを\l"
	.string "とらえて　いるんだ\p"
	.string "しらべて　みたけど　ただの\n"
	.string "ちしつ　じゃない\p"
	.string "うちゅうの　ちからを　あつめる　わざ\n"
	.string "{STR_VAR_1}の　ように\l"
	.string "つよく　なったり　よわく　なったり\p"
	.string "タツベイが　すむ　ばしょの　かべに\n"
	.string "しるしが　あるんだ……\l"
	.string "たいようと　つきの　しるしが\p"
	.string "ひるは　ソルロックが　ただよい\n"
	.string "よるは　ルナトーンが　あらわれる\p"
	.string "いしが　なにを　ねがうのか……\n"
	.string "さすがの　ボクにも　わからないな$"
#else
MeteorFalls_StevensCave_Text_CosmicHint:
	.string "STEVEN: Oh, yes. Perhaps you've\n"
	.string "heard it too.\p"
	.string "The SPACE CENTER registers a faint\n"
	.string "signal from deep within these falls.\p"
	.string "I've analyzed it. It is no mere\n"
	.string "geology. It ebbs and flows like\l"
	.string "{STR_VAR_1}, the move that draws\n"
	.string "strength from space itself.\p"
	.string "Down where the BAGON live, there are\n"
	.string "marks on the wall…\l"
	.string "The sun, and the moon.\p"
	.string "By day, SOLROCK drift through these\n"
	.string "caves. By night, LUNATONE.\p"
	.string "What a stone might wish for,\n"
	.string "even I couldn't tell you.$"
#endif
