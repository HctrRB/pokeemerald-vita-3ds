AbandonedShip_EngineRoom_MapScripts::
	map_script MAP_SCRIPT_ON_RESUME, AbandonedShip_EngineRoom_OnResume
	.byte 0

@ Diving in the pool goes back down into the flooded hold.
AbandonedShip_EngineRoom_OnResume:
	setdivewarp MAP_ABANDONED_SHIP_FLOODED_HOLD, 12, 4
	end
