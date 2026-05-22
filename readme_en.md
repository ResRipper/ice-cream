# Ice cream

> [中文](./readme.md)
>
> GitHub cannot render LaTeX equations and symbols correctly, please clone this repo before reading.

This isn't a recipe, but rather simple instructions on how to create one based on the ingredients available to you.

## Ingredients

- Total solid (TS) $=$ fat + MSNF + sugar + stabilizer + emulsifier, law required > 35~36%
- Water = 100% - TS% (Normally 55~65%)

| Type                       | Description                                                      | Source/Example                   | Normal range                                         |
| -------------------------- | ---------------------------------------------------------------- | -------------------------------- | ---------------------------------------------------- |
| Fat                        |                                                                  | Milk, butter, cream, milk powder | law required > 8~10%                                 |
| Milk-solids-not-fat (MSNF) |                                                                  | Milk, butter, cream, milk powder | 9~12%, usually decrease when adding more fat         |
| Sweetener                  |                                                                  | Sucrose, syrup                   |                                                      |
| Stabilizer                 | Increase viscosity to trap more air, make final product smoother | Cornstarch, egg yolk             | Depends, normally 0.25~1% (combined with emulsifier) |
| Emulsifier                 | Break up the oil molecules (similar to dish soap )               | Egg yolk, soy lecithin           | Depends                                              |

### Calculate

There are some handy scripts I have created to simplify the calculation:

> Use weight ratio, not volume

- `data/cal_original.py`: DoL calculator
    - Prerequisites: Marimo, Altair, Numpy, Scipy and Pandas
    - `marimo run ./.../calculate_mo.py`
    - [View on marimo.app](https://marimo.app/?src=https://raw.githubusercontent.com/ResRipper/ice-cream/refs/heads/main/calculator/calculate_mo.py)
- `data/*.json`: Ratio of fat & MSNF in different product
    - Upload all files to the calculator

#### Steps

1. Select ingredients

   Check the packaging:

    - Milk:
        - MSNF: normally labeled as **gram per 100g**
        - Fat: check the **total fat** on the [Nutrition Facts Label](https://www.fda.gov/food/nutrition-facts-label/how-understand-and-use-nutrition-facts-label), it is normally labeled as **g/100mL**, you will need to measure the weight and calculate the **gram per gram** value

    - Butter:
        - Fat: Check the nutrition facts label
        - MSNF: $\approx (1 - Fat\%) \times 9\%$ if no wash during production

    - Milk powder
        > Using skim milk powder can greatly reduce the required ingredient amount
        - Fat: Check the nutrition facts label
        - MSNF: $\approx 100 - (fat\% + moisture\%)$

2. Define percentage of each ingredient and the weight of the final product

    1. Fat & sugar

        Industry normally use the 9-point hedonic scale to measure the degree of liking the customer feel about the product or service, the number itself is called the degree of liking (DOL). 1 means dislike extremely, 9 means like extremely. The percentage of fat and sugar can be determine by the [degree of liking (DOL) equation](https://www.journalofdairyscience.org/article/S0022-0302(96)76561-X/pdf):

        Set $X_{1}$ as sugar percentage, $X_{2}$ as fat percentage, $Y$ as the DOL, then

        - Texture and mouthfeel DOL
            $$
                Y_{1} = 1.78X_{1} + 0.37X_{2} - 0.06X_{1}^{2} - 0.02X_{2}^{2} - 8.37
            $$
        - Flavor DOL
            $$
                Y_{2} = 1.62X_{1} + 0.54X_{2} - 0.05X_{1}^{2} - 0.01X_{2}^{2} - 9.74
            $$
        - Overall DOL
            $$
                Y_{3} = 1.76X_{1} + 0.49X_{2} - 0.06X_{1}^{2} - 0.01X_{2}^{2} - 10.05
            $$

        We normally only use the overall DOL. The DOL equation is a surface in 3D space, which means there will be multiple solution for each valid DOL.

    2. MSNF

        Once after you defined the fat and sugar percentage, you can calculate the MSNF percentage.

        The Rothwell method was used in the past, but has now been replaced by the [empirical method](https://dairyprocessinghandbook.tetrapak.com/chapter/ice-cream):

        - The MSNF factor represents the ratio of MSNF to water, 17 is considered balanced.

        $$
            MSNF\% = \frac{\text{MSNF factor} \times (100-(\text{fat+sugar+other solid})\%)}{100 + \text{MSNF factor}}
        $$

3. Calculate freezing point depression (FPD)

    The freezing point depression is the difference between 0 degrees and the freezing point of the mixture. It is being used to evaluate the firmness of the final product and the freezing process.

    1. Calculate the equivalent amount of sucrose (sucrose equivalence, SE) per `100g` of the mixture

        > [!Note]
        > - Only white sugar (refined sucrose) is normally found in the kitchen, so other types of sugar are from the equation
        > - Whey solid is rarely found in kitchen, so it is removed

        $$
            SE = 0.545 \times MSNF\% + S\%
        $$

         - $0.545 \times MSNF$: lactose in MSNF
         - $S$: Sucrose

    2. Calculate the equivalent concentration of sucrose (SCE) in water and its $FPD_{SE}$

        $$
            SCE = \frac{SE \times 100}{100 - TS\%}
        $$

        Then we can get the FPD associated with SE ($FPD_{SE}$) by:

        - Looking at the [table](<https://www.journalofdairyscience.org/article/S0022-0302(27)93845-4/pdf>)
        - Or use the model in [freezing_point.py](./freezing_point.py), which provide relatively good result

    3. Calculate the freezing point depression from salt in MSNF ($FPD_{SA}$)

        $$
            FPD_{SA} = \frac{2.37 \times MSNF\%}{100 - TS\%}
        $$

    4. Calculate the total freezing point depression

        $$
            FPD = FPD_{SA} + FPD_{SE}
        $$

    5. Plot the freezing curve by reducing water in the calculation of $FPD_{SA}$ and $SCE$

4. Evaluate the plot, change the proportion of the ingredients if needed

5. Calculate the weight of milk / butter / cream / milk powder base on the fat and MSNF percentage

6. Rest of the weight is water

### Example

> [!Warning]
> Not verified

- Ingredients

    | Name                       | Role       |
    | -------------------------- | ---------- |
    | Bakerdream Original Butter | MSNF & fat |
    | Anchor trim milk powder    | MSNF & fat |
    | White sugar                | Sweetener  |
    | Cornstarch                 | Stabilizer |
    | Soy lecithin               | Emulsifier |
    | Water                      |            |

- Proportion
    
    - DOL = 7.96
    - Total solid = 45.56%
    - Total weight: 500g
    - Assume 3% moisture in milk powder

        | Name       | Percentage | Weight |
        | ---------- | ---------- | ------ |
        | Fat        | 15%        | 75g    |
        | MSNF       | 14.56%     | 72.8g  |
        | Sugar      | 14%        | 70g    |
        | Stabilizer | 1%         | 5g     |
        | Emulsifier | 1%         | 5g     |

- Freezing curve

    - Start freezing at -1.86°C
    - Approximate 86.46% of water frozen at -18°C
    
    ![](./assets/example_fc.webp)

- Milk and butter weight

    | Variable | Name                       | Fat   | MSNF    |
    | -------- | -------------------------- | ----- | ------- |
    | $x$      | Bakerdream Original Butter | 0.853 | 0.01323 |
    | $y$      | Anchor trim milk powder    | 0.009 | 0.961   |

    $$
        fat: 0.853x + 0.009y = 75 \\
        MSNF: 0.01323x + 0.961y = 72.8 \\
        x \approx 87.138g, y \approx 74.555g
    $$

- Water
    $$
        Water = 500 - 87.132 - 75.154 - 70 - 5 - 5 = 258.307g
    $$

### Instructions

> - Whisk to add as much air as possible
> - Rapid cooling to avoid large crystals

1. Add the sugar, milk and water into a saucepan and heat over a medium-low heat, constantly.
2. Cut the butter into small pieces and add to the pan.
3. Continue to stir until everything melted and some small bubble appear around the edge.
4. Turn off the heat, add the cornstarch and soy lecithin, start whisking.
5. Continue whisking until the mixture has reached room temperature.
6. Cover the pan with plastic wrap, place it into the freezer (`-18°C`).
7. Whisk again every `30 minutes` until it fully solidify.

## Reference

- Guinard, J.-X., Zoumas-Morse, C., Mori, L., Panyam, D. & Kilara, A. Effect of Sugar and Fat on the Acceptability of Vanilla Ice Cream. Journal of Dairy Science 79, 1922–1927 (1996).
- Sono, R. et al. Heat Deterioration of Phospholipids. II. Isolation and Identification of New Thermally Deteriorated Products from Soybean Lecithin. Journal of Oleo Science 51, 191–202 (2002).
- Goff, H. D. & Hartel, R. W. Ice Cream. (Springer US, Boston, MA, 2013). doi:10.1007/978-1-4614-6096-1.
- ICE CREAM | Dairy Processing Handbook. https://dairyprocessinghandbook.tetrapak.com/chapter/ice-cream.
- Goff, H. D. Ice Cream Technology E-Book.
- Leighton, A. On the Calculation of the Freezing Point of Ice-Cream Mixes and of the Quantities of Ice Separated during the Freezing Process. Journal of Dairy Science 10, 300–308 (1927).
- W. Michael A. Mullan. Designing ice cream and gelato mixes and how to undertake mix calculations. Dairy Science and Food Technology. https://www.dairyscience.info/cheese-dairy/ice-cream/154-ice-cream-mix.html

## Special thanks

- [Dr. Michael Mullan](https://www.dairyscience.info/public/authors/46-site-coordinator.html) offered some guidence on how to correctly calculate the MSNF% in ice cream.
