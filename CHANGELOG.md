# Changes

## 0.1.0

The first version, with the Solow growth model of Chapter 5.

- `pm.solow()` opens the model in one line, and `pm.learn.solow()` reads the equations that a student types.
- Eight graphs: the Solow diagram, the diagram with output, the transition of output per person, transition dynamics, the golden rule, and three graphs with real data (the capital-output ratio, convergence, and investment).
- Population growth is part of the same function: `pm.solow(d=0.08, n=0.02)`.
- `pm.learn.model()` reads a model with any letters.
- Displayed equations use the notation of the book: a bar marks a parameter, a star marks a steady state, and t is the year. In the code, the names stay short: `s`, `d`, `A`, `n`, `k0`.
- `pm.data()` holds the data of Figures 5.3, 5.8, 5.9, and 5.10.
- The engine comes from pymacro101. ENGINE.md says which version, and what is different here.
- All checks run on our own computer before every push. The workflows on GitHub start only by hand.
