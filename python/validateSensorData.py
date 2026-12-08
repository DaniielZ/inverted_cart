# 9. posms: sensora datu pārbaude
# Nosacījumi ir mani pieņēmumi (specifikācijas sadaļu neredzēju):
#   nav NaN, leņķis ir robežās -0.3...0.3 rad, laiks aug ar soli 0.01 s

import numpy as np


def validateSensorData(t, theta):
    """Iet cauri datiem rindu pa rindai. Atgriež (True/False, teksts).
    Teksts saka, kas nav kārtībā un kurā datu rindā."""
    for k in range(len(t)):
        rinda = k + 1                                # cilvēks skaita no 1, nevis no 0

        # 1. vai ir tukša vērtība (NaN)?
        if np.isnan(t[k]) or np.isnan(theta[k]):
            return False, f"NaN vērtība, datu rinda {rinda}"

        # 2. vai leņķis ir robežās -0.3 ... 0.3 ?
        if abs(theta[k]) > 0.3:
            return False, f"leņķis {theta[k]:.3f} ir ārpus -0.3...0.3, datu rinda {rinda}"

        # 3. laika pārbaudes (no 2. rindas, jo vajag salīdzināt ar iepriekšējo)
        if k > 0:
            solis = t[k] - t[k - 1]                  # cik laika pagāja starp divām rindām
            if abs(solis) < 1e-6:
                return False, f"dublēts laiks, datu rinda {rinda}"
            if solis < 0:
                return False, f"laiks iet atpakaļ, datu rinda {rinda}"
            if abs(solis - 0.01) > 1e-6:
                return False, f"laika solis nav 0.01 s (iztrūkums), datu rinda {rinda}"

    return True, "dati ir derīgi"
