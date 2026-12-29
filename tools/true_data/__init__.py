"""True data in the models: what stands on the page and in the notebook of each function, area by area."""

from true_data import growth, identities, micro, money, policy, shortrun

TRUE_DATA = growth.PAGES | identities.PAGES | micro.PAGES | money.PAGES | policy.PAGES | shortrun.PAGES
