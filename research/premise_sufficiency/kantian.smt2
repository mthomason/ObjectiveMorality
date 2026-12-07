; Kantian verdict: 1 = IMPERMISSIBLE, 0 = PERMISSIBLE; verdict = (or a b).
(declare-const a Bool)
(declare-const b Bool)
(define-fun verdict () Int (ite (or a b) 1 0))
; {a = true} sufficient for IMPERMISSIBLE? Expect unsat.
(assert a)
(assert (not (= verdict 1)))
(check-sat)
(reset)
(declare-const a Bool)
(declare-const b Bool)
(define-fun verdict () Int (ite (or a b) 1 0))
; {b = false} sufficient for IMPERMISSIBLE? Expect sat with a = true.
(assert (not b))
(assert (not (= verdict 1)))
(check-sat)
(get-value (a))
