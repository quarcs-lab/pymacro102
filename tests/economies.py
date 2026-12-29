"""One line for each economy that the tests of the graphs use. Every graph of a model opens for every one of its lines."""

ECONOMIES = {
    "growth": ["pm.growth()", "pm.growth().change(g=0.03)", "pm.growth(g=-0.01)"],
    "production": ["pm.production(K=8, L=64)", "pm.production().change(K=2)", "pm.production(alpha=0.4).change(A=1.5, L=2)"],
    "romer": ["pm.romer(gamma=0.7)", "pm.romer().change(z=8)", "pm.romer(l=0.03).change(l=0.35)", "pm.romer(A0=1).change(n=0.03)"],
    "solow_romer": ["pm.solow_romer()", "pm.solow_romer().change(s=0.15)", "pm.solow_romer(K0=1).change(n=0.02)"],
    "labor_market": ["pm.labor_market()", "pm.labor_market().change(tau=0.25)", "pm.labor_market(w_bar=55).change(a_d=80)", "pm.labor_market(tau=0.1).change(a_s=20, b_d=2)", "pm.labor_market(tau=0.8)", "pm.labor_market(w_bar=65, tau=0.6).change(tau=0.8)"],
    "bathtub": ["pm.bathtub()", "pm.bathtub().change(f=0.3)", "pm.bathtub(u0=None).change(s=0.02)"],
    "quantity_theory": ["pm.quantity_theory()", "pm.quantity_theory().change(g_M=10)", "pm.quantity_theory(g_V=1).change(M0=200)"],
    "seigniorage": ["pm.seigniorage()", "pm.seigniorage().change(sigma=5)", "pm.seigniorage().change(V=16, g_Y=1)", "pm.seigniorage(sigma=7.5).change(sigma=2)"],
    "fisher": ["pm.fisher()", "pm.fisher().change(pi=8)", "pm.fisher(pi_e=2).change(pi=8)", "pm.fisher(tau=0.25).change(i=8)"],
    "is_curve": ["pm.is_curve()", "pm.is_curve().change(R=6)", "pm.is_curve(x=1/3).change(R=6)", "pm.is_curve().change(a=2, b=1)"],
    "is_mp": ["pm.is_mp()", "pm.is_mp().change(i=8)", "pm.is_mp().change(a=-2, pi=3)", "pm.is_mp(i=2, pi=2, a=-2, b=1, r_bar=2).change(f=4)"],
    "phillips_curve": ["pm.phillips_curve()", "pm.phillips_curve().change(Y_tilde=2)", "pm.phillips_curve().change(o=2)", "pm.phillips_curve(pi_start=10).change(Y_tilde=-2)"],
    "okun_law": ["pm.okun_law()", "pm.okun_law().change(Y_tilde=-2)", "pm.okun_law(Y_tilde=3).change(slope=0.3)", "pm.okun_law().change(g=-1, u_bar=4)"],
    "as_ad": ["pm.as_ad()", "pm.as_ad().change(o=2)", "pm.as_ad(pi_bar=4).change(pi_bar=2)", "pm.as_ad(years=9).change(a=2)", "pm.as_ad(b=1, m=1, nu=0.5, years=8).change(a=-2, f=4)", "pm.as_ad(pi_start=5).change(m=1)"],
    "deflationary_spiral": ["pm.deflationary_spiral()", "pm.deflationary_spiral().change(i_bar=5, a=-3)", "pm.deflationary_spiral(i_bar=0, pi_start=2).change(a=-2, f=4)"],
    "consumption": ["pm.consumption()", "pm.consumption().change(y_today=2)", "pm.consumption().change(R=0.5)", "pm.consumption().change(b_max=0)", "pm.consumption(f_today=1, beta=0.8, b_max=1)"],
    "investment": ["pm.investment()", "pm.investment().change(R=0.04)", "pm.investment().change(tau=0.35)", "pm.investment().change(K=0.5)", "pm.investment(gpk=0.01).change(A=0.4)", "pm.investment(tau=0.1, gpk=0.01).change(tau=0.35)"],
    "stock_price": ["pm.stock_price()", "pm.stock_price().change(g=0.02)", "pm.stock_price(g=0.02).change(R=0.07, dividend=4)"],
    "government_debt": ["pm.government_debt()", "pm.government_debt().change(i=0.05)", "pm.government_debt().change(d=0)", "pm.government_debt(i=0.05).change(d=-1, b0=150)"],
    "foreign_debt": ["pm.foreign_debt()", "pm.foreign_debt().change(r=0.02)", "pm.foreign_debt().change(nx=0.03)", "pm.foreign_debt(f0=-0.5).change(g=0.02)"],
    "trade": ["pm.trade()", "pm.trade().change(L_s=600)", "pm.trade().change(z_n=20)", "pm.trade(L_s=100).change(x_s=120)"],
    "currency_peg": ["pm.currency_peg()", "pm.currency_peg().change(fall=0.1)", "pm.currency_peg(fall=0.05).change(i_w=0.02)", "pm.currency_peg().change(P_w=101.2, E_fix=1)"],
    "exchange_rate": ["pm.exchange_rate()", "pm.exchange_rate(n=5).change(i=0.06)", "pm.exchange_rate().change(pi=0.04)", "pm.exchange_rate().change(P=120)"],
    "open_economy": ["pm.open_economy()", "pm.open_economy().change(R_w=7)", "pm.open_economy(b_nx=0).change(a=2)", "pm.open_economy(years=1).change(o=2, m=1)"],
    "dsge": ["pm.dsge()", "pm.dsge().change(A=0.9)", "pm.dsge().change(tau=0.1)", "pm.dsge(W_bar=0.75).change(P=1.05)", "pm.dsge(W_bar=0.75, xi=0.5).change(xi=0.9, A=0.97)", "pm.dsge(W_bar=0.6, xi=0).change(xi=1)", "pm.dsge(A=0.97).change(l=1)"],
    "growth_accounting": ["pm.growth_accounting()", "pm.growth_accounting().change(g_K=6)", 'pm.growth_accounting(country="China")', 'pm.growth_accounting(country="Japan", start=1970, end=1990, labor="hours").change(alpha=0.4)'],
    "development_accounting": ["pm.development_accounting()", "pm.development_accounting().change(h=1)", 'pm.development_accounting(country="Mexico").change(KY=1)', "pm.development_accounting(y=1.2)", "pm.development_accounting().change(y=1)", "pm.development_accounting(y=1)"],
    "convergence": ["pm.convergence()", "pm.convergence().change(alpha=0.6)", "pm.convergence(start=0.25).change(n=0.03)", "pm.convergence(start=1.3)"],
    "augmented_solow": ["pm.augmented_solow()", "pm.augmented_solow().change(s_K=0.3)", "pm.augmented_solow().change(s_H=0.15, n=0.02)", "pm.augmented_solow(k0=5, h0=2).change(beta=0.1)"],
    "institutions": ["pm.institutions()", "pm.institutions().change(noise=0)", "pm.institutions(confound=0).change(phi=1)", "pm.institutions().change(strength=0.2, psi=0)"],
}  # fmt: skip

# Models with the numbers of a real country. Their graphs "data" stand beside the usual ones.
REAL = [
    'pm.solow(country="Bolivia")',
    'pm.solow(country="Japan", start=1960, end=1990).change(s=0.2)',
    'pm.government_debt(country="Japan")',
    'pm.government_debt(country="Bolivia").change(d=1)',
]

# Two different economies in one graph: nothing changed there, and nothing was before.
TWO = [
    "pm.growth(g=0.01, y0=10).compare(pm.growth(g=0.03, y0=5, name='Mainland'))",
    "pm.solow(k0=1).compare(pm.solow(k0=1, s=0.15, name='Mainland'))",
    "pm.solow(A=1.2, name='Mainland').compare(pm.solow())",
    "pm.romer().compare(pm.romer(l=0.05, name='Mainland'))",
    "pm.solow_romer().compare(pm.solow_romer(s=0.15, name='Mainland'))",
    "pm.bathtub(u0=0.05).compare(pm.bathtub(name='United States'))",
    "pm.quantity_theory().compare(pm.quantity_theory(g_M=10, name='Mainland'))",
    "pm.phillips_curve(Y_tilde=2).compare(pm.phillips_curve(Y_tilde=2, nu=1, name='Mainland'))",
    "pm.as_ad(m=2, o=3, name='Strict').compare(pm.as_ad(m=0.1, o=3, name='Patient'))",
    "pm.deflationary_spiral(a=-3).compare(pm.deflationary_spiral(a=-3, i_bar=5, name='Mainland'))",
    "pm.government_debt().compare(pm.government_debt(i=0.05, name='Mainland'))",
    "pm.foreign_debt().compare(pm.foreign_debt(r=0.02, name='Mainland'))",
    "pm.open_economy(R_w=7).compare(pm.open_economy(R_w=7, b_nx=0, name='Mainland'))",
    "pm.dsge(A=0.9).compare(pm.dsge(A=0.95, name='Mainland'))",
    "pm.dsge(W_bar=0.75).compare(pm.dsge(W_bar=0.75, xi=0.9, name='Mainland'))",
    "pm.convergence().compare(pm.convergence(alpha=0.6, name='Mainland'))",
    "pm.augmented_solow().compare(pm.augmented_solow(s_K=0.3, name='Mainland'))",
    "pm.trade().compare(pm.trade(L_s=600, name='Mainland'))",
]

# The functions for data analysis: every graph of each call goes through the browser too
STUDIES = [
    "pm.country_profile()",
    'pm.country_profile("Japan", compare_with=None, start=1980)',
    "pm.business_cycle()",
    'pm.business_cycle("Japan", smooth=150)',
    'pm.relationship("investment_rate", "gdp_per_person", year=2019, log="y")',
    'pm.relationship("population", "gdp_per_person", log="both")',
    'pm.relationship("money_growth", "inflation", start=2000, end=2023)',
    'pm.relationship("growth", "change of unemployment", country="United States")',
    'pm.relationship("population", "real_gdp", country="Bolivia", log="both")',
]
