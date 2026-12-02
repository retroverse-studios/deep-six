# Rail Ghost: ledger

Bytes after every build that matters. ROM free is counted to $FFE0: a game has 4,064 bytes (decision 27).

| Date | Build | ROM free | RAM used | Stack | Notes |
|---|---|---|---|---|---|
| 2026-12-02 | M1: the lane kernel | 2,696 of 4,064 | 53 of 128 | 4 of 8 | No game. The kernel is 143 bytes and its footer 95. Its set-up in vertical blank is 187 and its tables 19. The kernel's tables are 70. The cart's pictures and colours 132, the objects' 178, Text48 and the font 166. Reset and the main loop 99, the shared helpers 49. The test's logic is 218 and will go. The SWEEP build's is 87 more. 12 bytes lie in two gaps before page boundaries. Vertical blank keeps 28.1 lines spare, overscan 21.1, and 18.9 in the SWEEP build with everything made again at random each frame. Decision 64 |
| 2026-12-02 | M2: the model | no ROM change | | | The track generator, its rules and the cart's moves in `tools/railghost_model.py`, gate 7 in `tools/prove_track.py`, the four seeds from `tools/find_seeds.py`. A run is 4,663 frames. For the cartridge at M3: the lane's kind takes four bits for a ninth picture, the double gap, so the kind tables grow by 2 bytes and the pictures by about 10; the generator keeps 4 bytes a lane of history, 12 in all, and the cart about 6 more than section 7 counts. Decision 65 |
