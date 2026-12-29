from figures import Figure

US = "United States"
THREE = 'pm.facts.unemployment_rate(["United States", "Europe", "Japan"])'
EUROPE = {"unrate_us": US, "unrate_europe": "Europe", "unrate_japan": "Japan"}
PATHS = {"unemployment_rate": "What happened", "cbo_no_stimulus": "Forecast without the program", "cbo_low": "Forecast with a small effect of the program", "cbo_high": "Forecast with a large effect of the program"}
SURVEY = {"employment_actual": "What happened"} | {f"spf_{y}q{q}": f"Forecast of {y} Q{q}" for y, q in ((2007, 4), (2008, 1), (2008, 2), (2008, 3), (2008, 4), (2009, 1), (2009, 2), (2009, 3), (2009, 4))}

FIGURES = [
    Figure("1.2", "pm.facts.employment_rate()", "the employment rate in the United States", "ch01/fig1-2.csv", {"emp_pop_ratio": US}),
    Figure("7.1", "pm.facts.employment_rate()", "the employment rate in the United States", "ch07/fig7-1.csv", {"emp_pop_ratio": US}),
    Figure("1.4", THREE, "unemployment in the United States, Europe, and Japan", "ch01/fig1-4.csv", EUROPE),
    Figure("7.7", THREE, "unemployment in the United States, Europe, and Japan", "ch07/fig7-7.csv", EUROPE),
    Figure("7.2", "pm.facts.unemployment_rate()", "unemployment in the United States", "ch07/fig7-2.csv", {"unemployment_rate": US}),
    Figure("10.9", "pm.facts.unemployment_rate(start=2000)", "unemployment in two recessions", "ch10/fig10-9.csv", {"unemp_rate": US}),
    Figure("11.6", "pm.facts.unemployment_forecasts()", "forecasts of unemployment from 2009, and what happened", "ch11/fig11-6.csv", PATHS),
    Figure("7.10", 'pm.facts.number_of_jobs(measure="manufacturing")', "jobs in manufacturing in the United States", "ch07/fig7-10.csv", {"manufacturing_emp_millions": US}),
    Figure("9.4", 'pm.facts.number_of_jobs(measure="monthly change")', "the change in the number of jobs from month to month", "ch09/fig9-4.csv", {"emp_change_pct": US}),
    Figure("10.7", "pm.facts.number_of_jobs()", "the number of jobs in the United States since 2000", "ch10/fig10-7.csv", {"nonfarm_emp": US}),
    Figure("13.18", "pm.facts.job_forecasts()", "forecasts of the number of jobs, and what happened", "ch13/fig13-18.csv", SURVEY),
    Figure("2.3", "pm.facts.labor_share()", "the labor share in the United States", "ch02/fig2-3.csv", {"labor_share": US}, scale=100, differs="The library writes the share in percent."),
    Figure("7.8", "pm.facts.wages_and_education()", "the wage premium of a college degree, and the share of workers with one", "ch07/fig7-8.csv", {"college_premium_pct": "Wage premium of a college degree", "college_share_employment_pct": "Share of people with a college degree"}, differs="The library shows the wage premium in percent, and the book in log points: 58 percent are 46 log points."),
    Figure("7.11", "pm.facts.top_income_share()", "the income share of the richest 0.1 percent in the United States and France", "ch07/fig7-11.csv", {"top01_share_us": US, "top01_share_france": "France"}),
    Figure("7.12", "pm.facts.growth_by_income_group()", "growth of income from the poorest to the richest people"),
    Figure("20.13", "pm.facts.unit_labor_costs()", "unit labor costs in five countries of the euro area", "ch20/fig20-13.csv", {"ulc_grc": "Greece", "ulc_ita": "Italy", "ulc_esp": "Spain", "ulc_fra": "France", "ulc_deu": "Germany"}),
]  # fmt: skip
