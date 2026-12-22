void main()
{
    if (OBJECT_SELF != GetFirstPC() || !GetIsPlayerMadeCharacter(OBJECT_SELF)) return;
    int nScan = #2DAMEMORY27#;
    if (!GetHasSpell(nScan, OBJECT_SELF)) GrantSpell(nScan, OBJECT_SELF);
}
