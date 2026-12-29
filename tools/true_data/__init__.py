"""The section "With true data" of each model: on its page of the website and in its notebook. One file for each group of models."""

from true_data import growth, identities, policy

TRUE_DATA = growth.PAGES | policy.PAGES | identities.PAGES
