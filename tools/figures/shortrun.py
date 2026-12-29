from figures import Figure

US = "United States"
SIX = 'pm.facts.real_output(["United States", "South Korea", "Sweden", "Germany", "United Kingdom", "Spain"], start="2019 Q4")'
GAP = {"short_run_output": "short_run_output", "d_inflation": "inflation_change"}

FIGURES = [
    Figure("10.6", SIX, "real GDP in the pandemic in six countries", "ch10/fig10-6.csv", {"gdp_index_usa": US, "gdp_index_kor": "South Korea", "gdp_index_swe": "Sweden", "gdp_index_deu": "Germany", "gdp_index_gbr": "United Kingdom", "gdp_index_esp": "Spain"}),
    Figure("12.14", "pm.facts.real_output()", "real GDP in the United States since 2015", "ch12/fig12-14.csv", {"real_gdp": US}),
    Figure("9.2", "pm.facts.actual_and_potential_output()", "actual and potential GDP in the United States", "ch09/fig9-2.csv", {"gdp_actual": "Actual GDP", "gdp_potential": "Potential GDP"}),
    Figure("14.5", 'pm.facts.actual_and_potential_output(measure=["actual", "potential", "potential as seen in 2007"])', "potential GDP, estimated in 2007 and today", "ch14/fig14-5.csv", {"gdp_actual": "Actual GDP", "gdp_potential_latest": "Potential GDP", "gdp_potential_2007": "Potential GDP as seen in 2007"}),
    Figure("9.3", "pm.facts.short_run_output()", "short-run output in the United States", "ch09/fig9-3.csv", {"short_run_output": US}),
    Figure("10.8", "pm.facts.short_run_output(start=2000)", "short-run output in two recessions", "ch10/fig10-8.csv", {"short_run_output": US}),
    Figure("9.7", "pm.facts.short_run_output_and_inflation()", "the Phillips curve in the data of the United States", "ch09/fig9-7.csv", GAP, near=0.009),
    Figure("13.17", 'pm.facts.short_run_output_and_inflation(inflation="level")', "circles of output and inflation in the United States", "ch13/fig13-17.csv", {"output_gap": "short_run_output", "inflation": "inflation"}, differs="The book shows 1960 to 1985 and the years since then in two pictures. Choose them with start= and end=."),
    Figure("21.2", "pm.facts.short_run_output_and_inflation()", "the Phillips curve in the data of the United States", "ch09/fig9-7.csv", GAP, near=0.009),
    Figure("9.8", "pm.facts.short_run_output_and_unemployment()", "short-run output and unemployment in the United States", "ch09/fig9-8.csv", {"short_run_output": "short_run_output", "cyclical_unemployment": "cyclical_unemployment"}),
    Figure("10.5", "pm.facts.pandemic_deaths_and_lost_output()", "deaths in the pandemic and lost output", "ch10/fig10-5.csv", {"deaths_pm_2023_03_22": "deaths", "gdp_loss_2022q3": "lost_output"}, index="country"),
]  # fmt: skip
