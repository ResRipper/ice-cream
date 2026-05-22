# 冰激凌

> [English](./readme_en.md)
>
> GitHub 的 LaTeX 渲染有点问题，会导致公式和符号显示错误，请 clone 后再看

本文并不提供食谱，而是简单讲解如何从原料参数计算出一份可用的冰激凌材料表。

## 原料

- 总固形物（Total solid，TS）$=$ 脂肪 + MSNF + 甜味剂 + 稳定剂 + 乳化剂, 法律规定 > 35~36%
- 水占比 = 100% - TS%（通常为 55～65%）

| 类别                                    | 描述                                               | 来源/示例              | 正常范围                                 |
| --------------------------------------- | -------------------------------------------------- | ---------------------- | ---------------------------------------- |
| 脂肪                                    |                                                    | 牛奶，黄油，奶油，奶粉 | 法律规定 > 8~10%                         |
| 非脂乳固体（Milk-solids-not-fat，MSNF） |                                                    | 牛奶，黄油，奶油，奶粉 | 9~12%，通常随脂肪比率升高而降低          |
| 甜味剂                                  |                                                    | 蔗糖，糖浆             |                                          |
| 稳定剂                                  | 提高粘稠度以在产品中打入更多空气，并可以提升顺滑感 | 玉米淀粉，蛋黄         | 视情况而定，与乳化剂加起来一般在 0.25~1% |
| 乳化剂                                  | 打破油脂分子链，将油脂分散开（与洗洁精类似）       | 蛋黄，大豆卵磷脂       | 视情况而定                               |

## 计算

我提供了一些用于简化计算的小工具：

> [!Warning]
> 所有数据都是重量比

- `calculator/calculate_mo.py`：基于最高 DoL 的冰激凌配方与属性计算器
    - 需安装 Marimo, Altair, Numpy, Scipy 和 Pandas
    - 执行：`marimo run ./.../calculate_mo.py`
    - [在线版本](https://marimo.app/?src=https://raw.githubusercontent.com/ResRipper/ice-cream/refs/heads/main/calculator/calculate_mo.py)
- `data/*.json`：不同原料中的脂肪和 MSNF 的占比
    - 打开计算器后在最上方的文件框中上传

### 步骤

1. 选择原料

   检查包装上的信息：

    - 牛奶
        - MSNF：通常以 **g/100g** 提供
        - 脂肪：检查[营养成分表](https://www.fda.gov/food/nutrition-facts-label/how-understand-and-use-nutrition-facts-label)中的**总脂肪重量**，通常单位为 **g/100mL**，然后称重并计算出 **g/g** 比率

    - 黄油
        - MSNF：$\approx (1 - Fat\%) \times 9\%$（假设生产阶段没有水洗过程）
        - 脂肪：检查营养成分表

    - 奶粉
        > 脱脂乳粉可以大幅减少所需原料总量
        - 脂肪：检查营养成分表
        - MSNF：$\approx 100 - (fat\% + moisture\%)$

2. 决定原料占比和产物重量

    1. 脂肪与糖

        行业中通常会使用总分为 9 的量表来测量消费者对产品的喜好程度（Degree of Liking，DOL），其中 1 代表强烈厌恶，9 代表强烈偏好。产物中的脂肪和糖的占比可通过 [DoL 公式](https://www.journalofdairyscience.org/article/S0022-0302(96)76561-X/pdf)进行估算：

        设 $X_{1}$ 为糖百分比，$X_{2}$ 为脂肪百分比，$Y$ 为 DoL，那么可知

        - 质感与口感 DoL
            $$
                Y_{1} = 1.78X_{1} + 0.37X_{2} - 0.06X_{1}^{2} - 0.02X_{2}^{2} - 8.37
            $$
        - 风味 DoL
            $$
                Y_{2} = 1.62X_{1} + 0.54X_{2} - 0.05X_{1}^{2} - 0.01X_{2}^{2} - 9.74
            $$
        - 总评 DoL
            $$
                Y_{3} = 1.76X_{1} + 0.49X_{2} - 0.06X_{1}^{2} - 0.01X_{2}^{2} - 10.05
            $$

        一般只需用到总评 DoL。

    2. MSNF

        在计算了脂肪和糖的占比后，就可以计算 MSNF 占比。

        过去常用 Rothwell 法，但现在正逐渐被[经验法](https://dairyprocessinghandbook.tetrapak.com/chapter/ice-cream)所替代，因此下文将使用经验法进行计算：

        - MSNF 因数代表了非脂乳固体与水的比例，一般认为 17 是比较平衡的值

        $$
            MSNF\% = \frac{\text{MSNF factor} \times (100-(\text{fat+sugar+other solid})\%)}{100 + \text{MSNF factor}}
        $$

3. 计算凝固点下降量（Freezing Point Depression，FPD）

    FPD 是指冰点（0 度）与混合物凝固点的温度差，被用于评判产物的硬度与凝固程度。

    1. 计算每 `100g` 混合物的蔗糖量（Sucrose Equivalence，SE）

        > [!Note]
        > - 家庭厨房中一般只有白糖（即高纯蔗糖），因此下方公式中的其它糖类型已被移除
        > - 家庭厨房中一般没有乳清固体，因此已从公式中移除

        $$
            SE = 0.545 \times MSNF\% + S\%
        $$

         - $0.545 \times MSNF$：MSNF 中的乳清估算量
         - $S$：蔗糖

    2. 计算相对于水的等效蔗糖浓度（Equivalent Concentration of Sucrose，SCE）和 SE 对应的 FPD（$FPD_{SE}$）

        $$
            SCE = \frac{SE \times 100}{100 - TS\%}
        $$

        然后使用以下方法之一计算 $FPD_{SE}$：

        - [查表](https://www.journalofdairyscience.org/article/S0022-0302(27)93845-4/pdf)
        - 使用 [freezing_point.py](./calculator/freezing_point.py) 进行估算

    3. 计算 MSND 中的盐带来的凝固点下降量（$FPD_{SA}$）

        $$
            FPD_{SA} = \frac{2.37 \times MSNF\%}{100 - TS\%}
        $$

    4. 计算总凝固点下降量

        $$
            FPD = FPD_{SA} + FPD_{SE}
        $$

    5. 通过逐步减少水占比来计算 $FPD_{SA}$ 和 $SCE$，并画出凝固曲线

        - 常见存放温度：-18°C
        - 适合食用时水的凝固比率约为 65~70%

4. 检查曲线图并按需修改占比

5. 通过占比计算原料量

6. 剩余的产物质量即水量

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

## 参考

- Guinard, J.-X., Zoumas-Morse, C., Mori, L., Panyam, D. & Kilara, A. Effect of Sugar and Fat on the Acceptability of Vanilla Ice Cream. Journal of Dairy Science 79, 1922–1927 (1996).
- Sono, R. et al. Heat Deterioration of Phospholipids. II. Isolation and Identification of New Thermally Deteriorated Products from Soybean Lecithin. Journal of Oleo Science 51, 191–202 (2002).
- Goff, H. D. & Hartel, R. W. Ice Cream. (Springer US, Boston, MA, 2013). doi:10.1007/978-1-4614-6096-1.
- ICE CREAM | Dairy Processing Handbook. https://dairyprocessinghandbook.tetrapak.com/chapter/ice-cream.
- Goff, H. D. Ice Cream Technology E-Book.
- Leighton, A. On the Calculation of the Freezing Point of Ice-Cream Mixes and of the Quantities of Ice Separated during the Freezing Process. Journal of Dairy Science 10, 300–308 (1927).
- W. Michael A. Mullan. Designing ice cream and gelato mixes and how to undertake mix calculations. Dairy Science and Food Technology. https://www.dairyscience.info/cheese-dairy/ice-cream/154-ice-cream-mix.html

## 致谢

- [Dr. Michael Mullan](https://www.dairyscience.info/public/authors/46-site-coordinator.html) 为 MSNF 占比计算提供了一些指导
