AbandonedShip_EngineRoomUpper_MapScripts::
	.byte 0

@ The cracked floor in the bottom left corner gives way over the storage
@ room on B1F: the fall lands at (7, 6) there.
AbandonedShip_EngineRoomUpper_EventScript_FallThroughFloor::
	lockall
	setmetatile 1, 10, 0x327, FALSE
	special DrawWholeMapView
	delay 20
	applymovement LOCALID_PLAYER, Movement_SetInvisible
	waitmovement 0
	playse SE_FALL
	delay 60
	setwarp MAP_ABANDONED_SHIP_ROOM_B1F, WARP_ID_NONE, 7, 6
	special DoFallWarp
	waitstate
	end

AbandonedShip_EngineRoomUpper_EventScript_ItemEscapeRope::
	finditem ITEM_ESCAPE_ROPE
	end
