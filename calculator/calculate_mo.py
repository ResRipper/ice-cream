#!/bin/python3
# Copyright 2026 ResRipper.
# SPDX-License-Identifier: Apache-2.0

#
#   Ice cream DoL optimizer
#       - Calculate the highest DoL solution with selected ingredients
#       = Calculate the freezing curve
#
#   Prerequisites:
#       - Marimo
#       - Altair
#       - Numpy
#       - Scipy
#       - Pandas
#
#   Run with:
#       > marimo run ./.../calculate_mo.py
#


import marimo

app = marimo.App(width='full')

with app.setup(hide_code=True):
    import altair
    import marimo as mo
    import numpy as np
    import pandas as pd
    from scipy import optimize


@app.class_definition(hide_code=True)
class DOL:
    """DoL data."""

    msnf_factor: float  # MSNF factor
    selected_igd: list  # Ingredient list

    others: float  # Total percentage of other ingredients

    # Optimization result
    result: optimize.OptimizeResult

    @staticmethod
    def fat(x: np.ndarray, selected_igd: list[dict]) -> float:
        """Calculate fat percentage in product.

        Args:
            x (np.ndarray): [sugar%, igd_0%, igd_1%, ...]
            selected_igd (list[dict]): Selected ingredients

        Returns:
            float: Percentage of fat in product
        """
        fat_data = [i['fat'] for i in selected_igd]
        return sum(np.array(x[1:]) * np.array(fat_data))

    @staticmethod
    def dol(x: np.ndarray, selected_igd: list[dict]) -> float:
        """DoL equation.

        Args:
            x (np.ndarray): [sugar%, igd_0%, igd_1%, ...]
            selected_igd (list[dict]): Selected ingredients

        Returns:
            float: DoL
        """
        fat_data = [i['fat'] for i in selected_igd]
        fat = sum(np.array(x[1:]) * np.array(fat_data))
        return 1.76 * x[0] + 0.49 * fat - 0.06 * (x[0] ** 2) - 0.01 * (fat**2) - 10.05

    @staticmethod
    def msnf(x: np.ndarray, others: float, msnf_factor: float) -> float:
        """Calculate MSNF percentage.

        Args:
            x (np.ndarray): [sugar%, igd_0%, igd_1%, ...]
            others (float): Total percentage of other ingredients
            msnf_factor (float): MSNF factor

        Returns:
            float: MSNF percentage
        """
        return msnf_factor * (100 - (sum(x) + others)) / (100 + msnf_factor)

    def __init__(
        self,
        igds: list,
        others: float,
        msnf_factor: float = 17.0,
        min_fat: float = 10.0,
        max_fat: float = 30.0,
        min_msnf: float = 9.0,
        max_msnf: float = 15.0,
    ) -> None:
        """Calculate DoL data.

        Args:
            igds (list[dict]): List of ingredients
            others (float): Total percentage of other ingredients
            msnf_factor (float, optional): MSNF factor. Defaults to 17.0.
            min_fat (float, optional): Minium fat percentage. Defaults to 10.0.
            max_fat (float, optional): Maxium fat percentage. Defaults to 30.0.
            min_msnf (float, optional): Minium MSNF percentage. Defaults to 9.0.
            max_msnf (float, optional): Maxium MSNF percentage. Defaults to 15.0.
        """
        self.selected_igd = igds
        self.others = others
        self.msnf_factor = msnf_factor

        # Solve
        cons = [
            {'type': 'ineq', 'fun': lambda x: self.dol(x, self.selected_igd) - 1},  # DoL >= 1
            {
                'type': 'ineq',
                'fun': lambda x: 100 - (self.msnf(x, self.others, self.msnf_factor) + sum(x) + self.others),
            },  # Percentage sum <= 100
            {'type': 'ineq', 'fun': lambda x: self.fat(x, self.selected_igd) - min_fat},  # Fat - MIN
            {'type': 'ineq', 'fun': lambda x: max_fat - self.fat(x, self.selected_igd)},  # Fat - MAX
            {'type': 'ineq', 'fun': lambda x: self.msnf(x, self.others, self.msnf_factor) - min_msnf},  # MSNF - MIN
            {'type': 'ineq', 'fun': lambda x: max_msnf - self.msnf(x, self.others, self.msnf_factor)},  # MSNF - MAX
        ]

        self.result = optimize.minimize(
            fun=lambda x: -1 * self.dol(x, self.selected_igd),
            x0=np.array([1] * (len(self.selected_igd) + 1)),  # Start with 1%
            method='SLSQP',
            bounds=[[0, 100] for _ in range(len(self.selected_igd) + 1)],  # 0% <= igd% <= 100%
            constraints=cons,
        )


@app.class_definition(hide_code=True)
class Freeze:
    """Calculate freezing point data."""

    # Fitted freezing point args using data from
    # https://www.journalofdairyscience.org/article/S0022-0302(27)93845-4/pdf
    var_opt = np.array(
        [
            1.12542974e-05,
            -5.53190158e01,
            -7.49637347e-02,
            2.60164203e-01,
            3.85130455e-01,
            -3.34510315e-02,
            -1.15663304e02,
        ]
    )

    # Ingredients
    msnf: float  # Percentage of MSNF in mixture
    sugar: float  # Percentage of sucrose in mixture
    total_solid: float  # Total solid percentage

    # By eyeballing
    @staticmethod
    def __model(x, a, b, c, d, e, f, g):
        return -(a * (x + b) ** 2) + c * x + d + e * np.sin(f * x + g)

    def sce(self, frozen: float = 0.0) -> float:
        """Calculate equivalent concentration of sucrose (SCE) in water.

        Args:
            frozen (float, optional): Percentage of water frozen. Defaults to 0.0.

        Returns:
            float: Equivalent concentration of sucrose
        """
        return (0.545 * self.msnf + self.sugar) * 100 / ((100 - self.total_solid) * (1 - frozen / 100))

    def fpd_sce(self, sce: float) -> float:
        """Calculate freezing point depression contributed by equivalent concentration of sucrose.

        Args:
            sce (float): Equivalent concentration of sucrose

        Returns:
            float: freezing point
        """
        return self.__model(sce, *self.var_opt)

    def fpd_sa(self, frozen: float = 0.0) -> float:
        """Calculate the freezing point depression from salt in MSNF.

        Args:
            frozen (float, optional): Percentage of water frozen. Defaults to 0.0.

        Returns:
            float: freezing point depression
        """
        return -((2.37 * self.msnf) / ((100 - self.total_solid) * (1 - frozen / 100)))

    def freezing_point(self, frozen: float) -> float:
        """Freezing point of the mixture.

        Args:
            frozen (float, optional): Percentage of water frozen.

        Returns:
            float: freezing point
        """
        return self.fpd_sce(self.sce(frozen)) - self.fpd_sa(frozen)

    def __init__(self, msnf: float, sugar: float, total_solid: float):
        """Set mixture data.

        Args:
            msnf (float): Percentage of MSNF in mixture
            sugar (float): Percentage of sucrose in mixture
            total_solid (float): Total solid percentage
        """
        self.msnf = msnf
        self.sugar = sugar
        self.total_solid = total_solid


@app.cell(hide_code=True)
def upload():
    data_file = mo.ui.file(filetypes=['.json'], kind='area', multiple=True, label='Upload data files')
    mo.vstack([data_file])


@app.cell(hide_code=True)
def igd_select():
    import json

    data = [j for i in data_file.value for j in json.loads(i.contents)]

    selected_igd = mo.ui.table(data, label='Ingredient options')
    mo.vstack([selected_igd])
    return selected_igd


@app.cell(hide_code=True)
def spec_input():
    in_fat_min = mo.ui.number(label='Min fat %', start=0, stop=50, value=5)
    in_fat_max = mo.ui.number(label='Max fat %', start=0, stop=50, value=15)
    in_other = mo.ui.number(label='Other ingredients %', start=0, stop=50, value=1.0)
    in_msnf_f = mo.ui.number(label='MSNF factor', start=0, stop=80, value=17)
    in_msnf_min = mo.ui.number(label='Min MSNF %', start=0, stop=80, value=8)
    in_msnf_max = mo.ui.number(label='Max MSNF %', start=0, stop=80, value=15)

    mo.vstack([in_fat_min, in_fat_max, in_other, in_msnf_f, in_msnf_min, in_msnf_max])


@app.cell(hide_code=True)
def dol_calc():
    dol_data = DOL(
        selected_igd.value,
        msnf_factor=in_msnf_f.value,
        min_msnf=in_msnf_min.value,
        max_msnf=in_msnf_max.value,
        min_fat=in_fat_min.value,
        max_fat=in_fat_max.value,
        others=in_other.value,
    )


@app.cell(hide_code=True)
def data_display(dol_data: DOL):

    # DoL data
    stat = {
        'DoL': -1 * dol_data.result.fun,
        'MSNF %': dol_data.msnf(dol_data.result.x, dol_data.others, dol_data.msnf_factor),
        'Fat %': dol_data.fat(dol_data.result.x, dol_data.selected_igd),
    }
    comp = {'Sugar': dol_data.result.x[0]}
    i = 1
    for igd in dol_data.selected_igd:
        comp.update({igd['name']: dol_data.result.x[i]})
        i += 1
    comp.update({'Others': dol_data.others, 'Water': 100 - sum(dol_data.result.x)})

    # Freezing point
    freeze = Freeze(
        msnf=stat['MSNF %'],
        sugar=comp['Sugar'],
        total_solid=(stat['MSNF %'] + stat['Fat %'] + comp['Sugar'] + dol_data.others),
    )

    freeze_pct = np.linspace(0.0, 95, 950)

    temperature = []
    for i in freeze_pct:
        temperature.append(freeze.freezing_point(i))

    freezing_curve = pd.DataFrame({'frozen': freeze_pct, 'temp': temperature})

    brush = altair.selection_interval(encodings=['x'])  # Selectable area
    fc_chart = mo.ui.altair_chart(
        altair.Chart(freezing_curve, width='container').mark_line().encode(x='frozen', y='temp').add_params(brush),
        label='Freezing curve',
        chart_selection=False,
        legend_selection=False,
    )

    stat.update({'Freezing point (0%)': freeze.freezing_point(0.0), 'Freezing point (65%)': freeze.freezing_point(86)})

    mo.vstack([mo.ui.table(stat, label='Statistics'), mo.ui.table(comp, label='Percentages')])


@app.cell(hide_code=True)
def fc_plot():
    mo.vstack([fc_chart, mo.ui.table(fc_chart.value)])


if __name__ == '__main__':
    app.run()
