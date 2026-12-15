AbandonedShip_Room_B1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, AbandonedShip_Room_B1F_OnTransition
	map_script MAP_SCRIPT_ON_LOAD, AbandonedShip_Room_B1F_OnLoad
	.byte 0

@ After the League the floor by the far wall (7, 2) is cracked. With a
@ POKeMON that knows SURF and one that knows DIVE in the party it gives way
@ under the player: it breaks open, and the player sinks through it (as in
@ LAVARIDGE GYM) into the flooded hold below. Without them it holds. Once
@ the OLD SEA MAP is taken it has given way for good: a broken hole.
@ VAR_TEMP_1: 0 the game's own floor, 1 cracked, 2 cracked and giving way,
@ 3 broken.
AbandonedShip_Room_B1F_OnTransition:
	call AbandonedShip_Room_B1F_EventScript_CheckFloor
	end

AbandonedShip_Room_B1F_OnLoad:
	call AbandonedShip_Room_B1F_EventScript_CheckFloor
	call_if_eq VAR_TEMP_1, 1, AbandonedShip_Room_B1F_EventScript_DrawCrack
	call_if_eq VAR_TEMP_1, 2, AbandonedShip_Room_B1F_EventScript_DrawCrack
	call_if_eq VAR_TEMP_1, 3, AbandonedShip_Room_B1F_EventScript_DrawBrokenFloor
	end

AbandonedShip_Room_B1F_EventScript_CheckFloor:
	setvar VAR_TEMP_1, 0
	goto_if_unset FLAG_SYS_GAME_CLEAR, AbandonedShip_Room_B1F_EventScript_Return
	setvar VAR_TEMP_1, 3
	goto_if_set FLAG_ITEM_ABANDONED_SHIP_OLD_SEA_MAP, AbandonedShip_Room_B1F_EventScript_Return
	setvar VAR_TEMP_1, 1
	checkpartymove MOVE_SURF
	goto_if_eq VAR_RESULT, PARTY_SIZE, AbandonedShip_Room_B1F_EventScript_Return
	checkpartymove MOVE_DIVE
	goto_if_eq VAR_RESULT, PARTY_SIZE, AbandonedShip_Room_B1F_EventScript_Return
	setvar VAR_TEMP_1, 2
AbandonedShip_Room_B1F_EventScript_Return:
	return

AbandonedShip_Room_B1F_EventScript_DrawCrack:
	setmetatile 7, 2, 0x325, FALSE
	return

AbandonedShip_Room_B1F_EventScript_DrawBrokenFloor:
	setmetatile 7, 2, 0x2AA, TRUE
	return

AbandonedShip_Room_B1F_EventScript_FloorGivesWay::
	lockall
	setmetatile 7, 2, 0x2AA, FALSE
	special DrawWholeMapView
	setwarp MAP_ABANDONED_SHIP_FLOODED_HOLD, 0
	special DoLavaridgeGym1FWarp
	waitstate
	end
