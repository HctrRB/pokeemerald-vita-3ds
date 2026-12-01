// Bag and item actions of the new UI (Core 1). The game-side behaviour is the one of the current
// Vita UI (src/platform/vita/vita_ui_bag.c ExecuteUseItemAutonomously and vita_ui_party.c
// ApplyBagItemToMon), which stays selectable while the new UI is built.

#include <stdio.h>
#include <string.h>
#include "ui_internal.h"
#include "ui_game.h"
#include "platform/vita_extras.h"

#include "global.h"
#include "battle.h"
#include "battle_pyramid.h"
#include "berry.h"
#include "berry_powder.h"
#include "bike.h"
#include "coins.h"
#include "data.h"
#include "easy_chat.h"
#include "event_data.h"
#include "event_object_movement.h"
#include "event_scripts.h"
#include "evolution_scene.h"
#include "field_player_avatar.h"
#include "item.h"
#include "item_menu.h"
#include "item_use.h"
#include "mail.h"
#include "main.h"
#include "overworld.h"
#include "party_menu.h"
#include "pokemon.h"
#include "pokemon_summary_screen.h"
#include "script.h"
#include "task.h"
#include "constants/battle_frontier.h"
#include "constants/easy_chat.h"
#include "constants/flags.h"
#include "constants/item.h"
#include "constants/item_effects.h"
#include "constants/items.h"
#include "constants/moves.h"
#include "constants/species.h"
#include "constants/vars.h"

// ---------- Pockets ----------

// The PYRAMID BAG is the bag on the Pyramid's floors, and in the lobby while its items are tossed
// (UiGame_UsePyramidBag, ChooseItemsToTossFromPyramidBag; the UI's close and reset end it)
static bool sPyramidBagForced;

static bool InPyramid(void)
{
    return sPyramidBagForced || CurrentBattlePyramidLocation() != PYRAMID_LOCATION_NONE;
}

bool UiGame_InPyramid(void)
{
    return InPyramid();
}

void UiGame_UsePyramidBag(bool on)
{
    sPyramidBagForced = on;
}

// Inside the Battle Pyramid every item goes to and comes from its own bag (battle_pyramid_bag.c)
static bool8 BagAdd(u16 item, u16 n)
{
    return InPyramid() ? AddPyramidBagItem(item, n) : AddBagItem(item, n);
}

static bool8 BagRemove(u16 item, u16 n)
{
    return InPyramid() ? RemovePyramidBagItem(item, n) : RemoveBagItem(item, n);
}

bool UiGame_BagRemove(uint16_t item, uint16_t n)
{
    return BagRemove(item, n);
}

int32_t UiGame_PocketItems(int32_t pocket, UiBagRow *rows, int32_t max)
{
    int32_t n = 0;
    if (InPyramid())
    {
        // The Battle Pyramid has its own 10-slot bag (shown in the ITEMS pocket)
        if (pocket != ITEMS_POCKET)
            return 0;
        const u16 *items = gSaveBlock2Ptr->frontier.pyramidBag.itemId[gSaveBlock2Ptr->frontier.lvlMode];
        const u8 *qty = gSaveBlock2Ptr->frontier.pyramidBag.quantity[gSaveBlock2Ptr->frontier.lvlMode];
        for (int32_t i = 0; i < PYRAMID_BAG_ITEMS_COUNT && n < max; i++)
            if (items[i] != ITEM_NONE && qty[i] > 0)
                rows[n++] = (UiBagRow){ items[i], qty[i] };
        return n;
    }
    const struct BagPocket *bp = &gBagPockets[pocket];
    for (uint32_t i = 0; i < bp->capacity && n < max; i++)
    {
        const uint16_t id = bp->itemSlots[i].itemId;
        const uint16_t q = (uint16_t)(bp->itemSlots[i].quantity ^ gSaveBlock2Ptr->encryptionKey);
        if (id != ITEM_NONE && q > 0)
            rows[n++] = (UiBagRow){ id, q };
    }
    return n;
}

void UiGame_SortPocket(int32_t pocket, int32_t mode)
{
    if (InPyramid())
        return;
    struct BagPocket *bp = &gBagPockets[pocket];
    UiBagRow rows[64];
    const int32_t n = UiGame_PocketItems(pocket, rows, 64);
    char na[24], nb[24];
    for (int32_t i = 1; i < n; i++)
    {
        const UiBagRow key = rows[i];
        int32_t j = i - 1;
        while (j >= 0)
        {
            int32_t cmp;
            if (mode == UI_SORT_NUMBER) cmp = (int32_t)rows[j].item - (int32_t)key.item;
            else if (mode == UI_SORT_MOST) cmp = (int32_t)key.qty - (int32_t)rows[j].qty;
            else if (mode == UI_SORT_LEAST) cmp = (int32_t)rows[j].qty - (int32_t)key.qty;
            else
            {
                UiGame_ItemName(rows[j].item, na, sizeof(na));
                UiGame_ItemName(key.item, nb, sizeof(nb));
                cmp = strcmp(na, nb);
            }
            if (cmp <= 0)
                break;
            rows[j + 1] = rows[j];
            j--;
        }
        rows[j + 1] = key;
    }
    for (uint32_t i = 0; i < bp->capacity; i++)
    {
        bp->itemSlots[i].itemId = (int32_t)i < n ? rows[i].item : ITEM_NONE;
        bp->itemSlots[i].quantity = (uint16_t)(((int32_t)i < n ? rows[i].qty : 0) ^ gSaveBlock2Ptr->encryptionKey);
    }
}

void UiGame_ItemDescription(uint16_t itemId, char *out, size_t cap)
{
    UiGame_Text(GetItemDescription(itemId), out, cap);
}

int32_t UiGame_ItemPocket(uint16_t itemId)
{
    return (int32_t)GetPocketByItemId(itemId) - 1;   // POCKET_* (1-based) -> *_POCKET
}

bool UiGame_ItemIsTmHm(uint16_t itemId)
{
    return GetPocketByItemId(itemId) == POCKET_TM_HM;
}

uint16_t UiGame_ItemMove(uint16_t itemId)
{
    return ItemIdToBattleMoveId(itemId);
}

bool UiGame_CanToss(uint16_t itemId)
{
    return GetItemImportance(itemId) == 0;
}

bool UiGame_CanRegister(uint16_t itemId)
{
    const ItemUseFunc fn = GetItemFieldFunc(itemId);
    return GetPocketByItemId(itemId) == POCKET_KEY_ITEMS && fn != NULL && fn != ItemUseOutOfBattle_CannotUse;
}

bool UiGame_CanGive(uint16_t itemId)
{
    return GetItemImportance(itemId) == 0;
}

void UiGame_Toss(uint16_t itemId, uint16_t n)
{
    BagRemove(itemId, n);
}

void UiGame_Register(uint16_t itemId)
{
    gSaveBlock1Ptr->registeredItem = (gSaveBlock1Ptr->registeredItem == itemId) ? ITEM_NONE : itemId;
}

// ---------- Using an item from the bag in the field ----------

static uint16_t sAfterItem;

static void AfterClose_EscapeRope(void)
{
    gSpecialVar_ItemId = ITEM_ESCAPE_ROPE;
    CreateTask(Task_UseDigEscapeRopeOnField, 8);
}

static void AfterClose_Bike(void)
{
    GetOnOffBike(PLAYER_AVATAR_FLAG_MACH_BIKE | PLAYER_AVATAR_FLAG_ACRO_BIKE);
}

static void AfterClose_PlantBerry(void)
{
    gSpecialVar_ItemId = sAfterItem;
    RemoveBagItem(sAfterItem, 1);
    LockPlayerFieldControls();
    ScriptContext_SetupScript(BerryTree_EventScript_ItemUsePlantBerry);
}

static void AfterClose_FieldFunc(void)
{
    // Match UseRegisteredKeyItemOnField(): field-use tasks expect controls and events locked
    // and unfreeze them when their action or message finishes.
    LockPlayerFieldControls();
    FreezeObjectEvents();
    PlayerFreeze();
    StopPlayerAvatar();
    gSpecialVar_ItemId = sAfterItem;
    const u8 tid = CreateTask(GetItemFieldFunc(sAfterItem), 8);
    gTasks[tid].data[3] = 1;   // used from the field shortcut, as the current Vita UI does
}

static UiUseResult UseSacredAsh(uint16_t itemId, char *msg, size_t cap)
{
    bool any = false;
    for (int32_t i = 0; i < UiGame_PartyCount(); i++)
    {
        struct Pokemon *mon = &gPlayerParty[i];
        if (GetMonData(mon, MON_DATA_IS_EGG) == 0 && GetMonData(mon, MON_DATA_HP) == 0)
        {
            const uint16_t maxHp = (uint16_t)GetMonData(mon, MON_DATA_MAX_HP);
            const uint32_t zero = 0;
            SetMonData(mon, MON_DATA_HP, &maxHp);
            SetMonData(mon, MON_DATA_STATUS, &zero);
            any = true;
        }
    }
    if (!any) { snprintf(msg, cap, UI_TR("It won't have any effect.")); return UI_USE_FAIL; }
    BagRemove(itemId, 1);
    snprintf(msg, cap, UI_TR("All fainted POKéMON were revived!"));
    return UI_USE_DONE;
}

UiUseResult UiGame_UseFromBag(uint16_t itemId, char *msg, size_t cap, void (**afterClose)(void))
{
    *afterClose = NULL;
    msg[0] = 0;
    if (ItemIsMail(itemId))
    {
        snprintf(msg, cap, UI_TR("It can't be used right now."));
        return UI_USE_FAIL;
    }
    if (itemId == ITEM_REPEL || itemId == ITEM_SUPER_REPEL || itemId == ITEM_MAX_REPEL)
    {
        if (VarGet(VAR_REPEL_STEP_COUNT) > 0) { snprintf(msg, cap, UI_TR("The REPEL is still in effect.")); return UI_USE_FAIL; }
        VarSet(VAR_REPEL_STEP_COUNT, GetItemHoldEffectParam(itemId));
        VarSet(VAR_LAST_REPEL, itemId);
        BagRemove(itemId, 1);
        snprintf(msg, cap, UI_TR("The REPEL was sprayed!"));
        return UI_USE_DONE;
    }
    if (itemId == ITEM_ESCAPE_ROPE)
    {
        if (!CanUseDigOrEscapeRopeOnCurMap()) { snprintf(msg, cap, UI_TR("It can't be used here.")); return UI_USE_FAIL; }
        BagRemove(itemId, 1);
        *afterClose = AfterClose_EscapeRope;
        return UI_USE_CLOSE;
    }
    if (itemId == ITEM_MACH_BIKE || itemId == ITEM_ACRO_BIKE)
    {
        if (!Overworld_IsBikingAllowed() || IsBikingDisallowedByPlayer()) { snprintf(msg, cap, UI_TR("You can't ride a BIKE here.")); return UI_USE_FAIL; }
        *afterClose = AfterClose_Bike;
        return UI_USE_CLOSE;
    }
    if (itemId == ITEM_SACRED_ASH)
        return UseSacredAsh(itemId, msg, cap);

    const ItemUseFunc fn = GetItemFieldFunc(itemId);
    if (fn == ItemUseOutOfBattle_Berry && IsPlayerFacingEmptyBerryTreePatch() == TRUE)
    {
        sAfterItem = itemId;
        *afterClose = AfterClose_PlantBerry;
        return UI_USE_CLOSE;
    }
    if (fn == ItemUseOutOfBattle_EnigmaBerry)
    {
        const u8 eff = GetItemEffectType(itemId);
        if (eff == ITEM_EFFECT_SACRED_ASH)
            return UseSacredAsh(itemId, msg, cap);
        if (eff == ITEM_EFFECT_NONE)
        {
            snprintf(msg, cap, UI_TR("It can't be used right now."));
            return UI_USE_FAIL;
        }
        return UI_USE_TARGET;
    }
    if (GetPocketByItemId(itemId) == POCKET_TM_HM || fn == ItemUseOutOfBattle_Medicine || fn == ItemUseOutOfBattle_RareCandy
        || fn == ItemUseOutOfBattle_PPUp || fn == ItemUseOutOfBattle_PPRecovery || fn == ItemUseOutOfBattle_ReduceEV
        || fn == ItemUseOutOfBattle_EvolutionStone || fn == ItemUseOutOfBattle_Berry)
        return UI_USE_TARGET;
    if (itemId == ITEM_COIN_CASE)
    {
        snprintf(msg, cap, UI_TR("Your COINS: %u"), (unsigned)GetCoins());
        return UI_USE_DONE;
    }
    if (itemId == ITEM_POWDER_JAR)
    {
        snprintf(msg, cap, UI_TR("Powder qty: %u"), (unsigned)GetBerryPowder());
        return UI_USE_DONE;
    }
    if (itemId == ITEM_WHITE_FLUTE || itemId == ITEM_BLACK_FLUTE)
    {
        if (itemId == ITEM_WHITE_FLUTE)
        {
            FlagSet(FLAG_SYS_ENC_UP_ITEM);
            FlagClear(FLAG_SYS_ENC_DOWN_ITEM);
            snprintf(msg, cap, UI_TR("Wild POKéMON will be lured."));
        }
        else
        {
            FlagSet(FLAG_SYS_ENC_DOWN_ITEM);
            FlagClear(FLAG_SYS_ENC_UP_ITEM);
            snprintf(msg, cap, UI_TR("Wild POKéMON will be repelled."));
        }
        return UI_USE_DONE;
    }
    if (itemId == ITEM_WAILMER_PAIL && !CanUseWailmerPailOnField())
    {
        snprintf(msg, cap, UI_TR("It can't be used here."));
        return UI_USE_FAIL;
    }
    if (fn == ItemUseOutOfBattle_Rod && !CanFishOnField())
    {
        snprintf(msg, cap, UI_TR("It can't be used here."));
        return UI_USE_FAIL;
    }
    if (fn != NULL && fn != ItemUseOutOfBattle_CannotUse && fn != ItemUseOutOfBattle_Mail)
    {
        sAfterItem = itemId;
        *afterClose = AfterClose_FieldFunc;
        return UI_USE_CLOSE;
    }
    snprintf(msg, cap, UI_TR("It can't be used right now."));
    return UI_USE_FAIL;
}

// ---------- Item on a party POKéMON ----------

static void Consume(uint16_t item)
{
    if (GetPocketByItemId(item) == POCKET_TM_HM)
    {
        const uint16_t move = ItemIdToBattleMoveId(item);
        if (move != MOVE_NONE && (IsMoveHm(move) || VitaExtras_GetFast(FAST_EXTRA_INFINITE_TMS) != 0))
            return;                     // HMs, and TMs with the infinite TMs extra, are not used up
    }
    BagRemove(item, 1);
}

static void Stats(struct Pokemon *mon, int16_t out[6], uint8_t *lv)
{
    static const u8 ids[6] = { MON_DATA_MAX_HP, MON_DATA_ATK, MON_DATA_DEF, MON_DATA_SPATK, MON_DATA_SPDEF, MON_DATA_SPEED };
    for (int32_t i = 0; i < 6; i++)
        out[i] = (int16_t)GetMonData(mon, ids[i]);
    *lv = (uint8_t)GetMonData(mon, MON_DATA_LEVEL);
}

static uint8_t sEvoSlot;
static uint16_t sEvoSpecies;

static void AfterClose_Evolve(void)
{
    CleanupOverworldWindowsAndTilemaps();
    gCB2_AfterEvolution = CB2_ReturnToField;
    BeginEvolutionScene(&gPlayerParty[sEvoSlot], sEvoSpecies, FALSE, sEvoSlot);
}

// Level up from a RARE CANDY: moves, then evolution (as party_menu.c does).
static uint8_t sLevelUpSlot;

static void CB2_LevelUpMoveChosen(void);

static void LevelUp_Evolve(void)
{
    struct Pokemon *const mon = &gPlayerParty[sLevelUpSlot];
    const uint16_t target = GetEvolutionTargetSpecies(mon, EVO_MODE_NORMAL, ITEM_NONE);
    if (target == SPECIES_NONE)
    {
        SetMainCallback2(CB2_ReturnToField);
        return;
    }
    gCB2_AfterEvolution = CB2_ReturnToField;
    BeginEvolutionScene(mon, target, TRUE, sLevelUpSlot);   // TRUE: B cancels it, as after a battle
}

static void LevelUp_Continue(bool8 firstMove)
{
    struct Pokemon *const mon = &gPlayerParty[sLevelUpSlot];
    for (;;)
    {
        const uint16_t result = MonTryLearningNewMove(mon, firstMove);
        firstMove = FALSE;
        if (result == MOVE_NONE)
            break;
        if (result == MON_HAS_MAX_MOVES)
        {
            ShowSelectMovePokemonSummaryScreen(gPlayerParty, sLevelUpSlot, (u8)(gPlayerPartyCount - 1),
                                               CB2_LevelUpMoveChosen, gMoveToLearn);
            return;
        }
        // MON_ALREADY_KNOWS_MOVE: next entry of the level. Anything else was learned in a free slot.
    }
    LevelUp_Evolve();
}

static void CB2_LevelUpMoveChosen(void)
{
    struct Pokemon *const mon = &gPlayerParty[sLevelUpSlot];
    const u8 replaced = GetMoveSlotToReplace();
    if (replaced < MAX_MON_MOVES)             // MAX_MON_MOVES: the new move was refused
    {
        RemoveMonPPBonus(mon, replaced);
        SetMonMoveSlot(mon, gMoveToLearn, replaced);
    }
    LevelUp_Continue(FALSE);
}

static void AfterClose_LevelUp(void)
{
    CleanupOverworldWindowsAndTilemaps();
    LevelUp_Continue(TRUE);
}

UiItemResult UiGame_ItemOnMon(int32_t slot, uint16_t item, UiStatDelta *delta, char *msg, size_t cap, void (**afterClose)(void))
{
    struct Pokemon *mon = &gPlayerParty[slot];
    *afterClose = NULL;
    msg[0] = 0;
    if (GetMonData(mon, MON_DATA_IS_EGG) != 0) { snprintf(msg, cap, UI_TR("It can't be used on an EGG.")); return UI_ITEM_FAIL; }

    if (GetPocketByItemId(item) == POCKET_TM_HM)
    {
        const uint16_t move = ItemIdToBattleMoveId(item);
        if (move != MOVE_NONE)
        {
            if (MonKnowsMove(mon, move)) { snprintf(msg, cap, UI_TR("It already knows that move.")); return UI_ITEM_FAIL; }
            if (!CanMonLearnTMHM(mon, (u8)(item - ITEM_TM01))) { snprintf(msg, cap, UI_TR("It can't learn that move.")); return UI_ITEM_FAIL; }
            if (GiveMoveToMon(mon, move) != MON_HAS_MAX_MOVES)
            {
                Consume(item);
                snprintf(msg, cap, UI_TR("It learned the move!"));
                return UI_ITEM_DONE;
            }
            return UI_ITEM_FORGET_MOVE;    // the screen asks which move to forget (UiGame_ReplaceMove)
        }
    }
    if (GetItemEffectType(item) == ITEM_EFFECT_EVO_STONE)
    {
        const uint16_t target = GetEvolutionTargetSpecies(mon, EVO_MODE_ITEM_USE, item);
        if (target == SPECIES_NONE) { snprintf(msg, cap, UI_TR("It won't have any effect.")); return UI_ITEM_FAIL; }
        BagRemove(item, 1);
        sEvoSlot = (uint8_t)slot;
        sEvoSpecies = target;
        *afterClose = AfterClose_Evolve;
        return UI_ITEM_CLOSE;
    }
    if (GetItemEffectType(item) == ITEM_EFFECT_PP_UP || item == ITEM_ETHER || item == ITEM_MAX_ETHER)
        return UI_ITEM_CHOOSE_MOVE;     // the screen asks which move (UiGame_ItemOnMove)

    Stats(mon, delta->before, &delta->levelBefore);
    if (PokemonUseItemEffects(mon, item, (u8)slot, 0, FALSE)) { snprintf(msg, cap, UI_TR("It won't have any effect.")); return UI_ITEM_FAIL; }
    Consume(item);
    CalculateMonStats(mon);
    Stats(mon, delta->after, &delta->levelAfter);
    if (GetItemFieldFunc(item) == ItemUseOutOfBattle_RareCandy && delta->levelAfter > delta->levelBefore)
    {
        sLevelUpSlot = (uint8_t)slot;
        *afterClose = AfterClose_LevelUp;
    }
    bool changed = delta->levelAfter != delta->levelBefore;
    for (int32_t i = 0; i < 6; i++)
        changed |= delta->after[i] != delta->before[i];
    snprintf(msg, cap, UI_TR("It was used."));
    return changed ? UI_ITEM_DELTA : UI_ITEM_DONE;
}

bool UiGame_ItemOnMove(int32_t slot, uint16_t item, int32_t moveIdx)
{
    struct Pokemon *mon = &gPlayerParty[slot];
    if (PokemonUseItemEffects(mon, item, (u8)slot, (u8)moveIdx, FALSE))
        return false;
    Consume(item);
    return true;
}

bool UiGame_ReplaceMove(int32_t slot, uint16_t item, int32_t moveIdx)
{
    struct Pokemon *mon = &gPlayerParty[slot];
    if (IsMoveHm((uint16_t)GetMonData(mon, MON_DATA_MOVE1 + moveIdx)))
        return false;               // HM moves can't be forgotten
    RemoveMonPPBonus(mon, (u8)moveIdx);
    SetMonMoveSlot(mon, ItemIdToBattleMoveId(item), (u8)moveIdx);
    Consume(item);
    return true;
}

bool UiGame_CanLearnTm(int32_t slot, uint16_t item, bool *known)
{
    struct Pokemon *mon = &gPlayerParty[slot];
    const uint16_t move = ItemIdToBattleMoveId(item);
    *known = MonKnowsMove(mon, move);
    return GetMonData(mon, MON_DATA_IS_EGG) == 0 && !*known && CanMonLearnTMHM(mon, (u8)(item - ITEM_TM01));
}

bool UiGame_GiveItem(int32_t slot, uint16_t item, uint16_t *previous)
{
    struct Pokemon *mon = &gPlayerParty[slot];
    *previous = (uint16_t)GetMonData(mon, MON_DATA_HELD_ITEM);
    if (ItemIsMail(item) || (*previous != ITEM_NONE && ItemIsMail(*previous)))
        return false;
    BagRemove(item, 1);
    if (*previous != ITEM_NONE && !BagAdd(*previous, 1))
    {
        BagAdd(item, 1);
        return false;
    }
    SetMonData(mon, MON_DATA_HELD_ITEM, &item);
    return true;
}

static uint8_t sMailGiveSlot;

static void CB2_AfterWriteMailFromUi(void)
{
    struct Pokemon *mon = &gPlayerParty[sMailGiveSlot];
    if (gSpecialVar_Result == FALSE)
    {
        const u16 mailItem = (u16)GetMonData(mon, MON_DATA_HELD_ITEM);
        TakeMailFromMon(mon);
        if (mailItem != ITEM_NONE)
            BagAdd(mailItem, 1);
    }
    SetMainCallback2(CB2_ReturnToField);
}

static void AfterClose_WriteMail(void)
{
    const u8 mailId = (u8)GetMonData(&gPlayerParty[sMailGiveSlot], MON_DATA_MAIL);
    CleanupOverworldWindowsAndTilemaps();
    DoEasyChatScreen(EASY_CHAT_TYPE_MAIL, gSaveBlock1Ptr->mail[mailId].words, CB2_AfterWriteMailFromUi, EASY_CHAT_PERSON_DISPLAY_NONE);
}

bool UiGame_GiveMailBegin(int32_t slot, uint16_t mailItem, void (**afterClose)(void))
{
    struct Pokemon *mon = &gPlayerParty[slot];
    if (!ItemIsMail(mailItem) || GetMonData(mon, MON_DATA_IS_EGG) != 0 || GetMonData(mon, MON_DATA_HELD_ITEM) != ITEM_NONE)
        return false;
    if (GiveMailToMonByItemId(mon, mailItem) == MAIL_NONE)
        return false;
    BagRemove(mailItem, 1);
    sMailGiveSlot = (uint8_t)slot;
    *afterClose = AfterClose_WriteMail;
    return true;
}

UiMailResult UiGame_TakeMail(int32_t slot, bool sendToPc)
{
    struct Pokemon *mon = &gPlayerParty[slot];
    const u16 item = (u16)GetMonData(mon, MON_DATA_HELD_ITEM);
    if (!ItemIsMail(item))
        return UI_MAIL_NONE;
    if (GetMonData(mon, MON_DATA_MAIL) >= MAIL_COUNT)    // MAIL_NONE or a corrupt id
    {
        // A MAIL item without its message can neither go to the PC nor be taken as an item;
        // without this the POKéMON could not be freed from the party. The item goes back to
        // the BAG when there is room, and is dropped otherwise.
        const u16 none = ITEM_NONE;
        SetMonData(mon, MON_DATA_HELD_ITEM, &none);
        BagAdd(item, 1);
        return UI_MAIL_ORPHAN_CLEARED;
    }
    if (sendToPc)
        return TakeMailFromMonAndSave(mon) != MAIL_NONE ? UI_MAIL_OK : UI_MAIL_NO_ROOM;
    if (!BagAdd(item, 1))
        return UI_MAIL_NO_ROOM;
    TakeMailFromMon(mon);
    return UI_MAIL_OK;
}

bool UiGame_TakeItem(int32_t slot, uint16_t *taken)
{
    struct Pokemon *mon = &gPlayerParty[slot];
    *taken = (uint16_t)GetMonData(mon, MON_DATA_HELD_ITEM);
    if (*taken == ITEM_NONE || ItemIsMail(*taken) || !BagAdd(*taken, 1))
        return false;
    const uint16_t none = ITEM_NONE;
    SetMonData(mon, MON_DATA_HELD_ITEM, &none);
    return true;
}

void UiGame_MoveInfo(int32_t slot, int32_t moveIdx, uint16_t *move, uint8_t *pp, uint8_t *maxPp)
{
    struct Pokemon *mon = &gPlayerParty[slot];
    *move = GetMonData(mon, MON_DATA_SANITY_IS_BAD_EGG) ? MOVE_NONE
          : UiGame_SafeMove(GetMonData(mon, MON_DATA_MOVE1 + moveIdx));
    *pp = (uint8_t)GetMonData(mon, MON_DATA_PP1 + moveIdx);
    *maxPp = *move ? (uint8_t)CalculatePPWithBonus(*move, (u8)GetMonData(mon, MON_DATA_PP_BONUSES), (u8)moveIdx) : 0;
}

void UiGame_MoveName(uint16_t move, char *out, size_t cap)
{
    UiGame_Text(gMoveNames[UiGame_SafeMove(move)], out, cap);
}
