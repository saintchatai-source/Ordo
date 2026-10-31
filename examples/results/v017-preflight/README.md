# Retained failed engineering preflight

The first v0.17 audit used source fingerprint `42f640ad26665b7d7f62509c41b62679c854e7ac2abadad5138ca7ab144a85ae`. It passed the original core gates, all six specified signature-procedure recoveries, and all 100 nuisance rejection checks. It failed the signature recovery gate because that gate also demanded that random profile samples nominate the chance model. Only 4/50 did so; fitted random fluctuations nominated other candidates in the remaining cases, without any surviving held-out identification.

The correction separates positive-procedure recovery from nuisance rejection, retains the complete nomination confusion matrix, and reruns the audit under a new source fingerprint. This is a correction to the audit's target, not evidence that random actors have a philosophical identity. This preflight is not a passing certificate. Its original records are retained here.
