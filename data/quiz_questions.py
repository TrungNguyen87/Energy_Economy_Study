"""Question bank for the Quiz Challenge page.

Each question is a dict:
    q: question text
    options: list of 4 answer strings
    answer: index (0-3) of the correct option
    explain: short explanation shown after answering
    topic: which lecture/topic it belongs to (for filtering)
"""

QUESTIONS = [
    # ---------------------------------------------------------------- Intro & history
    {
        "q": "What are the three goals of the 'energy trilemma'?",
        "options": [
            "Sustainability, reliability, affordability",
            "Growth, efficiency, equity",
            "Supply, demand, price",
            "Coal, gas, renewables",
        ],
        "answer": 0,
        "explain": "The energy trilemma balances sustainability (environmental/social constraints), "
                   "reliability (always meeting demand) and affordability (reasonable cost): these can conflict.",
        "topic": "Introduction",
    },
    {
        "q": "In 1865, William Stanley Jevons' 'The Coal Question' introduced what famous paradox?",
        "options": [
            "The Coase Theorem",
            "Jevons' Paradox: improving fuel efficiency can increase total consumption",
            "The missing money problem",
            "Peak oil theory",
        ],
        "answer": 1,
        "explain": "Jevons argued that making coal use more efficient lowers its effective cost, which can "
                   "expand its use so much that total consumption rises rather than falls.",
        "topic": "Introduction",
    },
    {
        "q": "Roughly what fraction of gross electricity generation in Germany came from renewables in 2024?",
        "options": ["About 20%", "About 35%", "About 58%", "About 90%"],
        "answer": 2,
        "explain": "Renewables reached about 58% of gross electricity generation in Germany in 2024.",
        "topic": "Introduction",
    },
    {
        "q": "Why is electrification of transport and heating considered critical for decarbonisation, even though "
             "it increases electricity demand?",
        "options": [
            "It reduces total system efficiency",
            "Low-emission electricity from wind/solar can displace fossil fuels in these sectors, and sector "
            "coupling is generally more efficient (e.g. heat pumps vs. gas boilers)",
            "It has no effect on emissions",
            "It is required by the Coase theorem",
        ],
        "answer": 1,
        "explain": "Electrification lets clean electricity substitute for fossil fuels directly, and processes "
                   "like heat pumps are often more efficient than their fossil equivalents.",
        "topic": "Introduction",
    },

    # ---------------------------------------------------------------- Energy balances
    {
        "q": "What is the correct order of energy definitions from source to end use?",
        "options": [
            "Final → Primary → Useful → Services",
            "Primary → Final → Useful → Services",
            "Useful → Primary → Final → Services",
            "Services → Useful → Final → Primary",
        ],
        "answer": 1,
        "explain": "Primary energy (as found in nature) is converted to final energy (as sold to consumers), "
                   "then to useful energy (after end-use conversion), delivering energy services.",
        "topic": "Energy Balances",
    },
    {
        "q": "Under the 'Fictive Efficiency Principle' used by IEA/Eurostat, how is the primary energy of wind "
             "and solar electricity counted?",
        "options": [
            "As if converted at the average efficiency of a fossil plant (~35-45%)",
            "As a 1-to-1 correspondence with electricity output (100% efficiency)",
            "As zero, since it's renewable",
            "Based on the actual physical conversion efficiency of the turbine/panel",
        ],
        "answer": 1,
        "explain": "The Fictive Efficiency (Physical Energy Accounting) Method assumes 100% conversion "
                   "efficiency for wind, solar and hydro: this is why it can make renewables look like a "
                   "smaller share of 'primary energy' than their real contribution.",
        "topic": "Energy Balances",
    },
    {
        "q": "1 kWh equals how many Joules?",
        "options": ["1,000 J", "3,600 J", "3,600,000 J (3.6 MJ)", "1,000,000 J"],
        "answer": 2,
        "explain": "1 kWh = 1000 W × 3600 s = 3,600,000 J = 3.6 MJ.",
        "topic": "Energy Balances",
    },
    {
        "q": "A generator's 'capacity factor' is defined as:",
        "options": [
            "Peak power divided by installed capacity",
            "Average power generation divided by power capacity",
            "Full load hours divided by capital cost",
            "Marginal cost divided by capacity",
        ],
        "answer": 1,
        "explain": "Capacity factor = average generation / capacity. Full load hours = capacity factor × 8760 h/a.",
        "topic": "Energy Balances",
    },
    {
        "q": "A 200 MW wind farm generates 525.6 GWh in a year. What are its capacity factor and full load hours?",
        "options": [
            "CF = 30%, FLH = 2628 h/a",
            "CF = 30%, FLH = 8760 h/a",
            "CF = 60%, FLH = 5256 h/a",
            "CF = 26.3%, FLH = 2300 h/a",
        ],
        "answer": 0,
        "explain": "CF = 525,600 MWh / (200 MW × 8760 h) = 0.30, and FLH = 0.30 × 8760 = 2628 h/a. "
                   "Equivalently FLH = E / P = 525,600 / 200 = 2628 h, which is the faster route.",
        "topic": "Energy Balances",
    },
    {
        "q": "A chain converts primary energy to final energy at 40% efficiency, then final to useful energy "
             "at 75%. How much primary energy is needed for 1 PJ of useful energy?",
        "options": ["0.30 PJ", "1.15 PJ", "3.33 PJ", "8.33 PJ"],
        "answer": 2,
        "explain": "Overall efficiency is the product, 0.40 × 0.75 = 0.30, so the primary requirement is "
                   "1 / 0.30 = 3.33 PJ. Efficiency losses multiply along the chain, which is why savings at "
                   "the end-use end are worth the most upstream.",
        "topic": "Energy Balances",
    },
    {
        "q": "Electricity reaches a building at 45% primary-energy efficiency and a gas boiler burns gas at "
             "90% efficiency. Above roughly what coefficient of performance (COP) does a heat pump use less "
             "primary energy than the boiler?",
        "options": ["COP > 1.0", "COP > 2.0", "COP > 3.5", "COP > 4.5"],
        "answer": 1,
        "explain": "Break-even is COP* = η_boiler / η_grid = 0.90 / 0.45 = 2.0. Real heat pumps average around "
                   "3 to 4, so they save primary energy even on a fossil-heavy grid: this is the core energy-balance "
                   "argument for electrifying heat.",
        "topic": "Energy Balances",
    },
    {
        "q": "Why can a country's measured primary energy consumption fall when a coal plant is replaced by "
             "wind farms generating the same electricity?",
        "options": [
            "Because electricity demand always falls when renewables are built",
            "Because under the physical energy content convention the coal plant's waste heat was counted as "
            "primary energy, while the wind farm's electricity is counted 1-to-1",
            "Because wind farms are excluded from energy statistics",
            "Because the electricity is exported rather than consumed",
        ],
        "answer": 1,
        "explain": "A 40%-efficient coal plant books 2.5 units of primary energy per unit of electricity; the "
                   "wind farm books 1. Nothing physical about the electricity changed, only the accounting "
                   "convention applied to the fuel that no longer gets burnt.",
        "topic": "Energy Balances",
    },

    # ---------------------------------------------------------------- Microeconomics
    {
        "q": "In a perfectly competitive market, what determines the market clearing price?",
        "options": [
            "The government",
            "The largest single producer",
            "The intersection of the aggregated inverse supply and demand curves",
            "The average of all bids",
        ],
        "answer": 2,
        "explain": "In a competitive market the price and volume are set where inverse supply meets inverse demand.",
        "topic": "Microeconomics",
    },
    {
        "q": "Demand p_D(Q) = 28 − 4Q and supply p_S(Q) = 1 + 5Q. What is the market clearing quantity?",
        "options": ["Q = 2", "Q = 3", "Q = 4", "Q = 5"],
        "answer": 1,
        "explain": "Solve 28 − 4Q = 1 + 5Q → 27 = 9Q → Q = 3 (and p = 16).",
        "topic": "Microeconomics",
    },
    {
        "q": "A per-unit tax on a good generally causes:",
        "options": [
            "An increase in total welfare with no losers",
            "A deadweight (welfare) loss, split between consumer and producer surplus, plus tax revenue",
            "Only a transfer from producers to the government with no other effect",
            "A decrease in the price paid by consumers",
        ],
        "answer": 1,
        "explain": "A tax raises the price to consumers, lowers the price received by producers, reduces the "
                   "quantity traded, and creates a deadweight loss, even though the tax revenue itself still "
                   "counts towards total welfare (if spent well).",
        "topic": "Microeconomics",
    },
    {
        "q": "For a firm that is a price taker in a perfectly competitive market, profit maximisation requires "
             "producing where:",
        "options": [
            "Price equals average cost",
            "Price equals marginal cost",
            "Marginal revenue equals zero",
            "Total revenue is maximised regardless of cost",
        ],
        "answer": 1,
        "explain": "For a price taker (dp/dQ = 0), profit maximisation gives p = dC/dQ, i.e. price equals "
                   "marginal cost.",
        "topic": "Microeconomics",
    },
    {
        "q": "A monopolist facing a linear demand curve p(Q) = a − bQ sets output where marginal revenue equals "
             "marginal cost. Compared to perfect competition, the monopoly outcome has:",
        "options": [
            "Lower price and higher quantity",
            "Higher price and lower quantity, reducing total welfare",
            "The same price and quantity",
            "Higher price but no change in welfare",
        ],
        "answer": 1,
        "explain": "A monopolist restricts output to raise price above marginal cost, which reduces both "
                   "consumer surplus and total welfare compared to the competitive outcome.",
        "topic": "Microeconomics",
    },
    {
        "q": "Electricity demand is typically described as inelastic mainly because:",
        "options": [
            "There are lots of substitutes and easy switching",
            "Consumers don't perceive real-time price changes and have few substitutes / hard to switch quickly",
            "Regulators fix the price by law everywhere",
            "Electricity has no marginal utility",
        ],
        "answer": 1,
        "explain": "Consumers rarely see real-time prices (hidden in monthly bills), lack easy substitutes, and "
                   "find switching cumbersome: all reasons demand responds only weakly to price.",
        "topic": "Microeconomics",
    },
    {
        "q": "As the number of firms N in a Cournot oligopoly increases towards infinity (with linear demand and "
             "identical linear costs), the market outcome approaches:",
        "options": [
            "The monopoly outcome",
            "The perfectly competitive outcome (price = marginal cost)",
            "A price of zero regardless of cost",
            "An unstable equilibrium",
        ],
        "answer": 1,
        "explain": "In the Cournot model, price = (a + N·c)/(N+1), which tends to c (the competitive price) as "
                   "N → ∞.",
        "topic": "Microeconomics",
    },

    # ---------------------------------------------------------------- Electricity markets & merit order
    {
        "q": "The 'merit order' ranks generators by:",
        "options": [
            "Age of the plant",
            "Increasing marginal cost",
            "Ownership structure",
            "CO₂ emissions only",
        ],
        "answer": 1,
        "explain": "The merit order stacks generators from lowest to highest marginal cost: this is the "
                   "electricity market's inverse supply curve.",
        "topic": "Electricity Markets",
    },
    {
        "q": "Why do zero-marginal-cost renewables like wind and solar reduce the market clearing price when "
             "they generate (the 'merit order effect')?",
        "options": [
            "They are always the marginal (price-setting) unit",
            "They enter at the bottom of the merit order and push more expensive plants out of the dispatch, "
            "so a cheaper plant often ends up setting the price",
            "Governments force the price down by law",
            "They increase total demand",
        ],
        "answer": 1,
        "explain": "Because they bid near zero, wind and solar enter first in the merit order, displacing "
                   "higher-cost plants and typically lowering the price set by the new marginal unit.",
        "topic": "Electricity Markets",
    },
    {
        "q": "'Unbundling' in EU electricity market liberalisation refers to:",
        "options": [
            "Combining generation, transmission and retail into one company",
            "Separating natural-monopoly network activities from competitive generation/retail activities",
            "Removing all electricity market regulation",
            "Nationalising all electricity companies",
        ],
        "answer": 1,
        "explain": "Unbundling separates grid operation (a natural monopoly, regulated) from generation and "
                   "retail (competitive activities) to prevent discrimination and cross-subsidy.",
        "topic": "Electricity Markets",
    },
    {
        "q": "Why can't electricity simply be traded once a month like many other commodities?",
        "options": [
            "It's illegal to trade electricity in advance",
            "Supply and demand must be balanced at every instant, storage is scarce/expensive, and demand plus "
            "wind/solar output vary constantly",
            "There is no demand for baseload electricity",
            "Electricity has no marginal cost",
        ],
        "answer": 1,
        "explain": "Because storage is limited and generation must equal consumption instant-by-instant, "
                   "electricity is traded in short time blocks (hourly/quarter-hourly), close to real time.",
        "topic": "Electricity Markets",
    },
    {
        "q": "A 'baseload' power plant is characterised by:",
        "options": [
            "Very high fuel cost and low fixed cost, running only a few hours a year",
            "Low fuel/running cost and high fixed cost, running nearly continuously (high full load hours)",
            "Zero marginal cost and zero fixed cost",
            "Only being able to run during peak demand",
        ],
        "answer": 1,
        "explain": "Baseload plants (traditionally nuclear, lignite) have low variable costs so they're cheapest "
                   "to run continuously, recovering their high fixed costs over many full load hours.",
        "topic": "Electricity Markets",
    },
    {
        "q": "What is the 'missing money problem' for peaking plants in an energy-only market?",
        "options": [
            "Peakers are illegal in most markets",
            "Peakers may not run often enough at high enough prices to recover their fixed costs from energy "
            "revenue alone",
            "Peakers always make excess profit",
            "It refers to underpriced fuel costs",
        ],
        "answer": 1,
        "explain": "If price spikes are rare or capped, infrequently-running peaking plants may not earn enough "
                   "revenue to cover their fixed costs: the 'missing money' that capacity mechanisms try to fix.",
        "topic": "Electricity Markets",
    },

    # ---------------------------------------------------------------- Energy trading
    {
        "q": "An electricity generator, who benefits when prices rise, is said to have a natural:",
        "options": ["Short position", "Long position", "Neutral position", "Hedged position"],
        "answer": 1,
        "explain": "Generators are naturally 'long' on electricity. Higher prices increase their revenue.",
        "topic": "Energy Trading",
    },
    {
        "q": "A generator with marginal cost 15 €/MWh sells a future at 20 €/MWh to lock in a profit. What "
             "position does this future give them?",
        "options": [
            "A long futures position",
            "A short futures position",
            "No position: futures don't create exposure",
            "An option position",
        ],
        "answer": 1,
        "explain": "Selling a future creates a short futures position: the generator now benefits if the spot "
                   "price falls below the future price, offsetting their long physical position.",
        "topic": "Energy Trading",
    },
    {
        "q": "A call option gives the holder:",
        "options": [
            "The obligation to buy at the strike price",
            "The right, but not the obligation, to buy at the strike price",
            "The right, but not the obligation, to sell at the strike price",
            "The obligation to sell at the strike price",
        ],
        "answer": 1,
        "explain": "A call option is the right (not obligation) to buy the underlying at the strike price; a "
                   "put option is the right to sell.",
        "topic": "Energy Trading",
    },
    {
        "q": "In a Contract for Difference (CfD), if the market price is BELOW the strike price:",
        "options": [
            "The generator pays the difference to the purchaser/government",
            "The generator receives the difference from the purchaser/government",
            "Nothing happens",
            "The contract is cancelled",
        ],
        "answer": 1,
        "explain": "In a CfD the generator is topped up: if market price < strike price, they receive the "
                   "difference; if market price > strike price, they pay it back.",
        "topic": "Energy Trading",
    },
    {
        "q": "A 'balance responsible party' (BRP) is responsible for:",
        "options": [
            "Setting the wholesale price",
            "Balancing its balancing group's feed-in and consumption for each settlement period, including "
            "through trading",
            "Regulating network tariffs",
            "Operating the transmission grid",
        ],
        "answer": 1,
        "explain": "The BRP must ensure their balancing group's schedule matches actual feed-in/consumption; "
                   "deviations incur imbalance fees.",
        "topic": "Energy Trading",
    },

    # ---------------------------------------------------------------- Financial management
    {
        "q": "According to the time value of money, €1000 today compared to €1000 in 3 years (at a positive "
             "interest rate) is:",
        "options": [
            "Worth less than €1000 in 3 years",
            "Worth exactly the same",
            "Worth more, because it can be invested and grow",
            "Impossible to compare",
        ],
        "answer": 2,
        "explain": "Money today can be invested to earn interest, so it is worth more than the same nominal "
                   "amount received later: this is why we discount future cash flows.",
        "topic": "Financial Management",
    },
    {
        "q": "The Net Present Value (NPV) of an investment is positive. What does this mean?",
        "options": [
            "The investment should be rejected",
            "The investment is expected to earn more than the discount/hurdle rate: it's worthwhile",
            "The investment has no risk",
            "The payback period is longer than the lifetime",
        ],
        "answer": 1,
        "explain": "NPV > 0 means the investment's discounted returns exceed its cost: it beats the "
                   "alternative of investing at the hurdle rate elsewhere.",
        "topic": "Financial Management",
    },
    {
        "q": "The Internal Rate of Return (IRR) is defined as:",
        "options": [
            "The interest rate at which NPV = 0",
            "The average annual profit",
            "The payback period",
            "The risk-free interest rate",
        ],
        "answer": 0,
        "explain": "IRR is the discount rate that makes NPV exactly zero; compare it to your hurdle rate to "
                   "decide whether to invest.",
        "topic": "Financial Management",
    },
    {
        "q": "LCOE (Levelised Cost of Energy) is calculated as:",
        "options": [
            "Total lifetime investment cost only, divided by capacity",
            "(Annualised fixed costs) / (annual production) + marginal cost",
            "Marginal cost minus fixed cost",
            "Market price divided by capacity factor",
        ],
        "answer": 1,
        "explain": "LCOE = (1/Q)(I₀·a(r,T) + B) + o: it spreads annualised capital and fixed O&M costs over "
                   "annual production, then adds the variable/marginal cost.",
        "topic": "Financial Management",
    },
    {
        "q": "WACC (Weighted Average Cost of Capital) combines:",
        "options": [
            "Only the cost of debt",
            "Only the cost of equity",
            "The return on equity and the after-tax cost of debt, weighted by their share of financing",
            "Government bond yields only",
        ],
        "answer": 2,
        "explain": "WACC = (E/(E+D))·r_e + (D/(E+D))·r_d·(1−t), blending equity and debt costs by their "
                   "financing share.",
        "topic": "Financial Management",
    },
    {
        "q": "Using debt (rather than equity) to finance a larger share of a project, when the total return "
             "exceeds the debt interest rate, is an example of:",
        "options": ["Hedging", "The leverage effect", "The Coase theorem", "Backwardation"],
        "answer": 1,
        "explain": "A higher debt-to-equity ratio 'leverages' the equity return upward, as long as the total "
                   "project return exceeds the interest rate on debt.",
        "topic": "Financial Management",
    },

    # ---------------------------------------------------------------- Investment in generation
    {
        "q": "A 'screening curve' plots:",
        "options": [
            "Annual cost per unit capacity against full load hours for different technologies",
            "CO₂ emissions against time",
            "Wind speed against turbine height",
            "Market price against time of day",
        ],
        "answer": 0,
        "explain": "Screening curves compare AC(FLH) = fixed cost + variable cost × FLH across technologies, "
                   "showing which is cheapest for a given utilisation.",
        "topic": "Investment",
    },
    {
        "q": "In a screening curve, a technology with a high y-intercept (fixed cost) and low slope "
             "(variable cost) is best suited for:",
        "options": [
            "Low full-load-hour (peaking) operation",
            "High full-load-hour (baseload) operation",
            "It doesn't matter: it's always optimal",
            "Only for balancing markets",
        ],
        "answer": 1,
        "explain": "High-fixed/low-variable-cost plants (like nuclear) need many operating hours to spread "
                   "their fixed costs: they're the baseload technology in the screening curve.",
        "topic": "Investment",
    },
    {
        "q": "The 'residual load' is defined as:",
        "options": [
            "Total demand plus wind and solar output",
            "Total demand minus wind and solar output",
            "Only industrial demand",
            "Peak demand divided by average demand",
        ],
        "answer": 1,
        "explain": "Residual load = load minus variable renewable generation; it's what dispatchable plants "
                   "(or storage) must cover.",
        "topic": "Investment",
    },
    {
        "q": "The 'Value of Lost Load' (VOLL) is used to:",
        "options": [
            "Price load shedding during scarcity, allowing even peaking plants to recover fixed costs during "
            "rare, extreme price events",
            "Set the minimum wage for grid workers",
            "Value electricity exports",
            "Calculate carbon prices",
        ],
        "answer": 0,
        "explain": "During scarcity, price can rise to VOLL. A proxy for how much consumers value not being "
                   "cut off, letting generators (including peakers) recover fixed costs during these hours.",
        "topic": "Investment",
    },

    # ---------------------------------------------------------------- Renewables support
    {
        "q": "A Feed-In Tariff (FIT) provides renewable generators with:",
        "options": [
            "A fixed amount of money per MWh produced, regardless of the market price",
            "Only a tax exemption",
            "A loan with zero interest",
            "A one-off capital grant only",
        ],
        "answer": 0,
        "explain": "A FIT guarantees a fixed €/MWh payment, insulating the generator entirely from market "
                   "price risk.",
        "topic": "Renewables Support",
    },
    {
        "q": "A market premium (as used in Germany's EEG) differs from a Feed-In Tariff because it:",
        "options": [
            "Pays the difference between a strike price and the technology's monthly market value, "
            "incentivising the generator to sell directly on the market",
            "Is exactly the same as a FIT",
            "Only applies to fossil generators",
            "Removes all price risk with no incentive effects",
        ],
        "answer": 0,
        "explain": "The market premium tops up the (monthly average) market value to the strike price, giving "
                   "generators an incentive to maximise their own market value (e.g. producing when prices "
                   "are high).",
        "topic": "Renewables Support",
    },
    {
        "q": "Why does the 'market value' of wind and solar tend to fall as their penetration increases (the "
             "traditional 'primal' explanation)?",
        "options": [
            "Because of rising fuel costs",
            "Because they produce simultaneously (correlated output), pushing down the price precisely when "
            "they're generating: they 'eat their own revenue'",
            "Because governments ban high renewable prices",
            "Because storage is banned",
        ],
        "answer": 1,
        "explain": "Since wind/solar output is correlated, high renewable output coincides with low prices "
                   "(merit order effect), reducing the average price they receive as penetration rises.",
        "topic": "Renewables Support",
    },
    {
        "q": "According to the lecture's 'dual perspective' on market value decline (Brown & Reichenberg), "
             "market value decline can be avoided at even very high renewable shares if:",
        "options": [
            "Renewables are pushed in with volume quotas/subsidies alone",
            "Renewables are drawn in via CO₂ pricing (rather than volume-based subsidies) with sufficient "
            "system flexibility",
            "There is no flexibility (storage/transmission) in the system",
            "The market value concept is abandoned entirely",
        ],
        "answer": 1,
        "explain": "If renewables enter because of a CO₂ price (an efficient system-wide signal) rather than "
                   "being forced in beyond the market equilibrium, market value need not decline, even up "
                   "to 100% renewables, given enough flexibility.",
        "topic": "Renewables Support",
    },
    {
        "q": "Green hydrogen is produced by:",
        "options": [
            "Steam reformation of methane with no CO₂ capture",
            "Steam reformation of methane with CO₂ capture and storage",
            "Electrolysis of water using renewable electricity",
            "Burning coal",
        ],
        "answer": 2,
        "explain": "Green hydrogen comes from electrolysing water with renewable electricity, producing no "
                   "direct greenhouse gas emissions (unlike grey or blue hydrogen).",
        "topic": "Renewables Support",
    },

    # ---------------------------------------------------------------- Grid
    {
        "q": "'Congestion rent' on a transmission line is calculated as:",
        "options": [
            "The line's construction cost",
            "The price difference between the two connected zones multiplied by the flow between them",
            "The sum of both zones' prices",
            "Zero, by definition",
        ],
        "answer": 1,
        "explain": "Congestion rent = ΔP × F, collected by the network/market operator when a constrained "
                   "line prevents prices from fully converging.",
        "topic": "The Grid",
    },
    {
        "q": "'Redispatch' refers to:",
        "options": [
            "The initial day-ahead market clearing",
            "Adjusting generation (and curtailing renewables) after market clearing to relieve internal "
            "transmission constraints not visible to the bidding-zone market",
            "Setting the CO₂ price",
            "A type of futures contract",
        ],
        "answer": 1,
        "explain": "Bidding zones ignore internal congestion; redispatch is the costly out-of-market "
                   "correction needed afterwards to keep physical flows within line limits.",
        "topic": "The Grid",
    },
    {
        "q": "'Nodal pricing' (used in the US) differs from Europe's typical zonal/bidding-zone system by:",
        "options": [
            "Ignoring all transmission constraints",
            "Setting a separate market clearing price at every network node, fully exposing internal "
            "transmission congestion",
            "Only applying to renewables",
            "Preventing any cross-border trade",
        ],
        "answer": 1,
        "explain": "Nodal pricing calculates a distinct price at every node, capturing all congestion "
                   "directly in prices rather than relying on ex-post redispatch.",
        "topic": "The Grid",
    },
    {
        "q": "What is FCR (Frequency Containment Reserve)?",
        "options": [
            "A market for CO₂ certificates",
            "The fastest-acting balancing reserve (formerly 'primary control'), activated automatically based "
            "on frequency deviations, within ~30 seconds",
            "A type of feed-in tariff",
            "A network tariff category",
        ],
        "answer": 1,
        "explain": "FCR is the fastest tier of balancing reserves, stabilising frequency automatically within "
                   "about 30 seconds; aFRR and mFRR follow more slowly.",
        "topic": "The Grid",
    },
    {
        "q": "In Germany's network tariff system, who pays for grid costs?",
        "options": [
            "Both generators and consumers pay, as in the UK",
            "Only consumers (loads) pay network fees; unlike many other countries, generators don't",
            "Only the government pays",
            "Only industrial consumers pay",
        ],
        "answer": 1,
        "explain": "Unlike the UK and some other markets, in Germany only loads pay grid fees: a point of "
                   "ongoing policy debate, especially given regional cost differences from renewables build-out.",
        "topic": "The Grid",
    },

    # ---------------------------------------------------------------- Resource management
    {
        "q": "Hotelling's Rule says that for an efficiently extracted, finite, non-renewable resource, the "
             "'scarcity rent' (price minus extraction cost) should:",
        "options": [
            "Stay constant over time",
            "Grow exponentially at the rate of interest",
            "Fall to zero immediately",
            "Be unrelated to the interest rate",
        ],
        "answer": 1,
        "explain": "Hotelling's Rule: p_t = c + λ(1+i)^t: the scarcity rent λ_t grows at the discount rate, "
                   "so resource owners are indifferent between extracting now or later.",
        "topic": "Resource Management",
    },
    {
        "q": "The 'backstop technology' in Hotelling-style models is:",
        "options": [
            "The cheapest possible extraction method",
            "An alternative technology that becomes competitive once the resource price rises high enough, "
            "capping the price trajectory",
            "A type of storage technology only",
            "A government subsidy",
        ],
        "answer": 1,
        "explain": "As the resource price rises with scarcity, it eventually reaches the cost of a substitute "
                   "(the backstop), which caps further price growth.",
        "topic": "Resource Management",
    },
    {
        "q": "Why does the real world often fail to follow Hotelling's Rule exactly?",
        "options": [
            "New discoveries increase reserves, extraction costs change with technology, and suppliers may "
            "have market power",
            "The rule is always exactly correct in practice",
            "Interest rates never change",
            "There is no such thing as a finite resource",
        ],
        "answer": 0,
        "explain": "Real markets see reserve growth from exploration, technology-driven cost changes (e.g. "
                   "fracking), OPEC-style market power, and demand shocks: all of which the simple model "
                   "assumes away.",
        "topic": "Resource Management",
    },
    {
        "q": "The Hubbert curve models resource extraction as following what shape over time?",
        "options": [
            "A straight line",
            "A logistic (S-shaped cumulative) curve, giving a bell-shaped production profile that peaks and "
            "then declines",
            "An ever-increasing exponential with no peak",
            "A random walk",
        ],
        "answer": 1,
        "explain": "Hubbert modelled production as the derivative of a logistic curve: production rises, "
                   "peaks, then declines as the finite resource is depleted.",
        "topic": "Resource Management",
    },

    # ---------------------------------------------------------------- Gas markets
    {
        "q": "The 'double marginalisation' problem in gas markets arises when:",
        "options": [
            "A single vertically-integrated monopoly sets prices",
            "Two independent monopolies (e.g. pipeline/producer and importer/retailer) each add their own "
            "markup non-cooperatively, leading to a higher price and lower welfare than either a competitive "
            "market or a single cooperating monopoly",
            "There is perfect competition along the whole value chain",
            "Gas prices are indexed to oil",
        ],
        "answer": 1,
        "explain": "Two independent monopolists stacking markups ('two monopolies is worse than one') results "
                   "in a higher retail price and lower total welfare than if they cooperated or faced "
                   "competition.",
        "topic": "Gas Markets",
    },
    {
        "q": "In a 'take-or-pay' long-term gas contract, who bears the volume risk?",
        "options": [
            "The exporter/producer",
            "The importer, who must pay for a minimum contracted volume even if they use less",
            "Neither party: volume risk doesn't exist in LTCs",
            "The transmission system operator",
        ],
        "answer": 1,
        "explain": "Take-or-pay shifts volume risk to the importer (they pay for the minimum take regardless "
                   "of use); price risk is often borne by the exporter via indexation.",
        "topic": "Gas Markets",
    },
    {
        "q": "Germany's gas network access model since 2006 is the:",
        "options": [
            "Point-to-point system",
            "Entry-exit system, enabling trading at a virtual hub independent of physical location",
            "Auction-only system",
            "First-come-first-served queue",
        ],
        "answer": 1,
        "explain": "The entry-exit system decouples transport contracts from specific routes, enabling a "
                   "virtual trading hub (like the German market area) independent of physical gas flow paths.",
        "topic": "Gas Markets",
    },
    {
        "q": "What triggered the extreme European gas price spike of 2021-2023?",
        "options": [
            "A sudden collapse in global gas demand",
            "Reduced Russian pipeline supply (especially after the 2022 invasion of Ukraine) combined with "
            "post-pandemic demand rebound and other supply factors",
            "A new EU gas subsidy",
            "Falling LNG shipping costs",
        ],
        "answer": 1,
        "explain": "Curtailed Russian gas flows, rebounding post-pandemic demand, and other supply "
                   "disruptions combined to push TTF prices to roughly 17× their previous equilibrium level.",
        "topic": "Gas Markets",
    },

    # ---------------------------------------------------------------- Carbon markets
    {
        "q": "A Pigouvian tax addresses a negative externality by:",
        "options": [
            "Banning the activity entirely",
            "Taxing the externality (e.g. €/tCO₂) so the price faced by the polluter reflects (some of) the "
            "social cost, incentivising reduction until marginal abatement cost equals the tax",
            "Subsidising the polluter",
            "Ignoring the external cost, since markets always self-correct",
        ],
        "answer": 1,
        "explain": "A Pigouvian tax internalises the externality: the firm reduces emissions until its "
                   "marginal abatement cost equals the tax rate.",
        "topic": "Carbon Markets",
    },
    {
        "q": "Under a Cap-and-Trade system (like the EU ETS), which is fixed by the regulator?",
        "options": [
            "The price of allowances",
            "The volume (cap) of allowed emissions: the price then emerges from trading",
            "Both price and volume are fixed",
            "Neither price nor volume is regulated",
        ],
        "answer": 1,
        "explain": "Cap-and-trade fixes the quantity (cap); the market then discovers the price through "
                   "trading of allowances: the reverse of a carbon tax, which fixes price and lets volume "
                   "adjust.",
        "topic": "Carbon Markets",
    },
    {
        "q": "The Coase Theorem, applied to a cap-and-trade system, states that:",
        "options": [
            "Allowances should always be auctioned, never given for free",
            "Regardless of how initial allowances are distributed, trading will reach the same socially "
            "efficient outcome (though the distribution of benefits will differ)",
            "Cap-and-trade never reaches an efficient outcome",
            "Only governments can hold allowances",
        ],
        "answer": 1,
        "explain": "The Coase Theorem implies the initial allocation of allowances doesn't affect the final "
                   "efficient equilibrium (given low transaction costs): only who benefits from it.",
        "topic": "Carbon Markets",
    },
    {
        "q": "The EU ETS Market Stability Reserve (MSR) was introduced to address:",
        "options": [
            "Excessive carbon prices",
            "A large surplus of allowances and resulting price volatility/weakness",
            "Insufficient industrial demand for allowances",
            "Currency exchange rate risk",
        ],
        "answer": 1,
        "explain": "The MSR adjusts future auction volumes to remove/add allowances depending on the total "
                   "surplus in circulation, addressing persistent oversupply and the 'waterbed effect'.",
        "topic": "Carbon Markets",
    },
    {
        "q": "Why might a carbon tax or ETS alone not be sufficient for efficient decarbonisation?",
        "options": [
            "Because carbon pricing is always perfectly efficient with no market failures",
            "Because of issues like price/investment uncertainty for cap-and-trade, under-incentivised new "
            "technologies, bounded consumer rationality, and regressive impacts on poorer households",
            "Because carbon pricing has no economic basis",
            "Because it would eliminate all emissions instantly",
        ],
        "answer": 1,
        "explain": "The lecture highlights several market failures (investment uncertainty, learning "
                   "externalities for new tech, bounded rationality, regressive distributional effects) that "
                   "justify complementary policies alongside carbon pricing.",
        "topic": "Carbon Markets",
    },

    # ---------------------------------------------------------------- Future / sector coupling
    {
        "q": "'Power-to-Gas' (P2G) refers to using electricity to:",
        "options": [
            "Directly power gas turbines with no conversion",
            "Electrolyse water into hydrogen, potentially combined further into methane or liquid fuels",
            "Increase gas prices",
            "Store natural gas underground",
        ],
        "answer": 1,
        "explain": "P2G/P2L uses electrolysis to make hydrogen from water and electricity, which can be "
                   "combined with carbon to make synthetic hydrocarbons for hard-to-decarbonise sectors.",
        "topic": "The Future",
    },
    {
        "q": "In a system with only zero-marginal-cost wind/solar and hydrogen storage, why isn't the price "
             "always zero?",
        "options": [
            "Because storage and hydrogen turbines have real costs, so they bid non-zero prices to recover "
            "them (electrolysers bid based on the value of the hydrogen they can sell later, turbines bid "
            "based on their generation cost)",
            "Because the government sets a fixed price",
            "Because renewables never have zero marginal cost",
            "Prices actually are always zero in that scenario",
        ],
        "answer": 0,
        "explain": "Storage introduces real (opportunity) costs into pricing: the hydrogen turbine's cost "
                   "sets a positive price when wind is scarce, and even the electrolyser bids above zero "
                   "since it can profit from selling the hydrogen later.",
        "topic": "The Future",
    },
    {
        "q": "'Additionality' in green hydrogen/PPA definitions refers to:",
        "options": [
            "Whether the associated renewable generation capacity is genuinely new/incremental, not just "
            "relabelled existing subsidised generation",
            "The total volume of hydrogen produced",
            "The price of hydrogen",
            "A tax exemption",
        ],
        "answer": 0,
        "explain": "Additionality requires that the renewable electricity used is genuinely new capacity "
                   "(not just an accounting relabel of existing subsidised generation) to ensure real climate "
                   "benefit.",
        "topic": "The Future",
    },
]
