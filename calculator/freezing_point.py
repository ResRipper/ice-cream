# Copyright 2025 ResRipper
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from functools import partial
from multiprocessing import Pool

import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import curve_fit

# https://www.journalofdairyscience.org/article/S0022-0302(27)93845-4/pdf
point_x = np.asarray(
    [
        3.59,
        6.85,
        10.84,
        15.83,
        19.8,
        22.58,
        25.64,
        28.51,
        32.22,
        35.14,
        37.86,
        43.72,
        45.62,
        50.02,
        54.74,
        59.46,
        64.55,
        69.74,
        75.91,
        82.35,
        88.67,
        95.94,
        102.7,
        111.3,
        121.0,
        131.6,
        143.1,
        153.8,
        165.6,
        181.7,
    ]
)  # x gram sugar/100g water
point_y = np.asarray(
    [
        -0.21,
        -0.4,
        -0.65,
        -0.95,
        -1.23,
        -1.37,
        -1.58,
        -1.77,
        -1.99,
        -2.15,
        -2.33,
        -2.71,
        -2.82,
        -3.13,
        -3.47,
        -3.81,
        -4.22,
        -4.6,
        -5.07,
        -5.65,
        -6.11,
        -6.76,
        -7.38,
        -8.06,
        -9.02,
        -9.93,
        -10.9,
        -11.69,
        -12.72,
        -13.8,
    ]
)  # freezing point


# By eyeballing
def __model(x, a, b, c, d, e, f, g):
    return -(a * (x + b) ** 2) + c * x + d + e * np.sin(f * x + g)


var_opt, pcov = curve_fit(__model, point_x, point_y)


def sce(msnf: float, sucrose: float, ts: float, frozen: float = 0.0) -> float:
    """Calculate equivalent concentration of sucrose (SCE) in water.

    Args:
        msnf (float): Percentage of MSNF in mixture
        sucrose (float): Percentage of sucrose in mixture
        ts (float): Total solid percentage
        frozen (float, optional): Percentage of water frozen. Defaults to 0.0.

    Returns:
        float: Equivalent concentration of sucrose
    """
    return (0.545 * msnf + sucrose) * 100 / ((100 - ts) * (1 - frozen / 100))


def fpd_sce(sce: float) -> np.float64:
    """Calculate freezing point depression contributed by equivalent concentration of sucrose.

    Args:
        sce (float): Equivalent concentration of sucrose

    Returns:
        np.float64: freezing point
    """
    return __model(sce, *var_opt)


def fpd_sa(msnf: float, ts: float, frozen: float = 0.0) -> float:
    """Calculate the freezing point depression from salt in MSNF.

    Args:
        msnf (float): Percentage of MSNF in mixture
        ts (float): Percentage of total solid in mixture
        frozen (float, optional): Percentage of water frozen. Defaults to 0.0.

    Returns:
        float: freezing point depression
    """
    return -((2.37 * msnf) / ((100 - ts) * (1 - frozen / 100)))


def freezing_point(
    frozen: float,
    msnf: float,
    sucrose: float,
    ts: float,
) -> float:
    """Freezing point of the mixture.

    Args:
        msnf (float): Percentage of MSNF in mixture
        sucrose (float): Percentage of sucrose in mixture
        ts (float): Total solid percentage
        frozen (float, optional): Percentage of water frozen.

    Returns:
        float: freezing point
    """
    return fpd_sce(sce(msnf, sucrose, ts, frozen)) - fpd_sa(msnf, ts, frozen)


def freezing_curve(
    msnf: float, sucrose: float, ts: float, plot: bool = False
) -> tuple[list[np.float64], list[np.float64]]:
    """Create freezing curve.

    Args:
        msnf (float): Percentage of MSNF in mixture
        sucrose (float): Percentage of sucrose in mixture
        ts (float): Total solid percentage
        plot (bool, optional): Show the data plot. Defaults to False.

    Returns:
        freeze_pct (list[np.float64]): Percentage of water frozen
        temperature (list[np.float64]): Freezing point of the mixture when specific percentage of water frozen
    """
    freeze_pct = np.linspace(0.0, 99.99, 301)
    temperature = []
    with Pool() as thread_pool:
        temperature = thread_pool.map(partial(freezing_point, msnf=msnf, sucrose=sucrose, ts=ts), freeze_pct)
    if plot:
        plt.plot(
            freeze_pct,
            temperature,
            '-',
            label='freezing curve',
        )
        plt.xlabel('Water frozen')
        plt.ylabel('Freezing point')
        plt.ylim(-50, 0)

        plt.legend()
        plt.show()
    return list(freeze_pct), temperature


if __name__ == '__main__':
    plt.plot(point_x, point_y, 'o--', label='raw')

    error = np.sqrt(np.diag(pcov))

    print(f"""-(a * (x + b) ** 2) + c * x + d + e * sin(f * x + g)
    Optimized parameters:
    a = {var_opt[0]}, error = {error[0]}
    b = {var_opt[1]}, error = {error[1]}
    c = {var_opt[2]}, error = {error[2]}
    d = {var_opt[3]}, error = {error[3]}
    e = {var_opt[4]}, error = {error[4]}
    f = {var_opt[5]}, error = {error[5]}
    g = {var_opt[6]}, error = {error[6]}
    """)

    test_point = np.linspace(0, 300, 301)
    plt.plot(
        test_point,
        __model(test_point, *var_opt),
        '-',
        label='fit',
    )

    plt.xlabel('Sucrose per 100g water')
    plt.ylabel('Freezing point')
    plt.legend()
    plt.show()
