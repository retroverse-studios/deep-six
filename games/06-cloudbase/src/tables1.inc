; tables1.inc: the things' colours and sizes, in the picture page's last
; bytes.

KCol    .byte $00, $00, $00, $0E, COL_EAGLE, COL_EAGLE      ; none, a bird's two flaps, a cap, an eagle's
KNus    .byte $00, $00, $00, $07, $05, $05      ; a cap is four times as wide, an eagle twice

; The kernel reads these with X and counts no page crossing.
        IF (KCol / 256) != ((KNus + 5) / 256)
            ECHO "a thing table crosses a page"
            ERR
        ENDIF
