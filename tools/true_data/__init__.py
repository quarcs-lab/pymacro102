"""True data in the models: what stands on the page and in the notebook of each function, area by area."""

from true_data import exchange, growth, identities, micro, money, policy, shortrun

TRUE_DATA = exchange.PAGES | growth.PAGES | identities.PAGES | micro.PAGES | money.PAGES | policy.PAGES | shortrun.PAGES
