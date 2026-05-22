# Copyright 2025 ResRipper.
# SPDX-License-Identifier: Apache-2.0

from argparse import ArgumentParser
from math import sqrt


def cal_fat(dol: float, sugar: float) -> list[float, float] | float | None:
    """Calculate fat percentage.

    Args:
        dol (float): Degree of like, 1~9
        sugar (float): Percentage of sugar

    Returns:
        list[float,float]|float|None:
            - `list[float, float]`: Multiple solutions
            - `float`: Single solution
            - `None`: No solution found
    """
    tmp = dol - 1.76 * sugar + 0.06 * (sugar**2) + 10.05
    delta = 0.49**2 - 0.04 * tmp
    match delta:
        case _ if delta < 0:
            return None

        case _ if delta == 0:
            result = (-0.49 + sqrt(delta)) / (-0.02)
            if result < 0:
                return None
            return result

        case _ if delta > 0:
            result = [(-0.49 + sqrt(delta)) / (-0.02), (-0.49 - sqrt(delta)) / (-0.02)]
            for val in result:
                if val < 0:
                    result.remove(val)
            if result == []:
                return None
            return result


def cal_sugar(dol: float, fat: float) -> list[float, float] | float | None:
    """Calculate sugar percentage.

    Args:
        dol (float): Degree of like, 1~9
        fat (float): Percentage of fat

    Returns:
        list[float,float]|float|None:
            - `list[float, float]`: Multiple solutions
            - `float`: Single solution
            - `None`: No solution found
    """
    tmp = dol - 0.49 * fat + 0.01 * (fat**2) + 10.05
    delta = 1.76**2 - 4 * 0.24 * tmp
    match delta:
        case _ if delta < 0:
            return None

        case _ if delta == 0:
            result = (-1.76 + sqrt(delta)) / (-0.12)
            if result < 0:
                return None
            return result

        case _ if delta > 0:
            result = [(-1.76 + sqrt(delta)) / (-0.12), (-1.76 - sqrt(delta)) / (-0.12)]
            for val in result:
                if val < 0:
                    result.remove(val)
            if result == []:
                return None
            return result


def cal_dol(sugar: float, fat: float) -> float | None:
    """Calculate degree of like (DOL).

    Args:
        sugar (float): Percentage of sugar
        fat (float): Percentage of fat

    Returns:
        float | None: DOL
    """
    result = 1.76 * sugar + 0.49 * fat - 0.06 * (sugar**2) - 0.01 * (fat**2) - 10.05
    if result < 0:
        return None
    return result


if __name__ == '__main__':
    parser = ArgumentParser('DOL Calculator')
    parser.add_argument('-d', '--dol', type=float, help='Degree of liking, 1~9')
    parser.add_argument('-f', '--fat', type=float, help='Percentage of fat')
    parser.add_argument('-s', '--sugar', type=float, help='Percentage of sugar')

    args = parser.parse_args()

    if args.dol:
        if args.fat:
            print(
                f'Output:\n    - DoL: {args.dol}\n    - Sugar: {cal_sugar(args.dol, args.fat)} %\n    - Fat: {args.fat} %'
            )
        elif args.sugar:
            print(
                f'Output:\n    - DoL: {args.dol}\n    - Sugar: {args.sugar} %\n    - Fat: {cal_fat(args.dol, args.sugar)} %'
            )
        else:
            raise ValueError('Percentage of fat or sugar missing!')
    elif args.fat and args.sugar:
        print(
            f'Output:\n    - DoL: {cal_dol(args.sugar, args.fat)}\n    - Sugar: {args.sugar} %\n    - Fat: {args.fat} %'
        )
