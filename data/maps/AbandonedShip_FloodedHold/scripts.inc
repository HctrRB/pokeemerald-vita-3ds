AbandonedShip_FloodedHold_MapScripts::
	map_script MAP_SCRIPT_ON_RESUME, AbandonedShip_FloodedHold_OnResume
	.byte 0

@ Surfacing (from the light water at the east end) comes up in the lower
@ engine room's pool.
AbandonedShip_FloodedHold_OnResume:
	setdivewarp MAP_ABANDONED_SHIP_ENGINE_ROOM, 9, 6
	end

@ The OLD SEA MAP: shown to the ferry's sailor at LILYCOVE CITY's harbor,
@ it takes the player to FARAWAY ISLAND (the game's own scripts, which the
@ map's distribution enabled with this flag).
AbandonedShip_FloodedHold_EventScript_ItemOldSeaMap::
	checkitem ITEM_OLD_SEA_MAP
	goto_if_eq VAR_RESULT, TRUE, AbandonedShip_FloodedHold_EventScript_Owned
	finditem ITEM_OLD_SEA_MAP
	checkitem ITEM_OLD_SEA_MAP
	goto_if_eq VAR_RESULT, FALSE, AbandonedShip_FloodedHold_EventScript_End
AbandonedShip_FloodedHold_EventScript_Owned:
	setflag FLAG_ITEM_ABANDONED_SHIP_OLD_SEA_MAP
	setflag FLAG_ENABLE_SHIP_FARAWAY_ISLAND
AbandonedShip_FloodedHold_EventScript_End:
	end
