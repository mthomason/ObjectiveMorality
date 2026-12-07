; Rawlsian verdict: 1 = UNJUST, 0 = JUST; verdict = (t < 0). Domain t in [-2, 2].
(set-logic QF_LIA)
(declare-const t Int)
(assert (and (>= t -2) (<= t 2)))
(define-fun verdict () Int (ite (< t 0) 1 0))
; t in [-2, -1] sufficient for UNJUST? Expect unsat.
(assert (and (>= t -2) (<= t -1)))
(assert (not (= verdict 1)))
(check-sat)
(reset)
(set-logic QF_LIA)
(declare-const t Int)
(assert (and (>= t -2) (<= t 2)))
(define-fun verdict () Int (ite (< t 0) 1 0))
; t in [-2, 0] sufficient for UNJUST? Expect sat with t = 0.
(assert (and (>= t -2) (<= t 0)))
(assert (not (= verdict 1)))
(check-sat)
(get-value (t))
