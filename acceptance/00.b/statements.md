# `00.b` The shared names of file 00, as code

1. **The kinds of node are the seven of section 2.1**
   - test

2. **The edges are the twelve of section 3**
   - test

3. **A node needs what it reaches through six edges**
   - test

4. **The skills are the seven of section 4**
   - test

5. **The three families are `reading`, `writing` and `oral`**
   - test

6. **The most that a kind of node can track**
   - test

7. **An attempt's context is one of seven**
   - test

8. **A question allows three tries**
   - test

9. **Every name has one spelling in Rust**
   - test

10. **A well-formed ID of each kind is read**
   - test

11. **A malformed ID is refused**
   - test

12. **Text that is not in NFC is no ID**
   - test

13. **A word's ID is its written form, a colon and its reading**
   - test

14. **A reading is one or more syllables, each of lowercase letters and then one tone digit from 1 to 5**
   - test

15. **A reading goes between its two notations**
   - test

16. **A sound's ID is one syllable**
   - test

17. **A phrase, a passage and a piece are named, and are no nodes**
   - test

18. **An ID is made from its parts**
   - test

19. **Rust and Python agree on every case**
   - test

20. **The signals of an attempt are the twelve of section 5.6**
   - test

21. **A scorer's version is a major and a minor number**
   - test

22. **An error that crosses a boundary has a code, a message and a detail**
   - test

23. **A capture's file is named from its attempt**
   - test

24. **Media is asked for by an address of the program's own**
   - test

25. **The files of the installed program are named as section 8 names them**
   - test

26. **The crate `contracts` is a member of the workspace**
   - test, passes on empty code: the crate's manifest and sources are in place already, and the stubs require nothing but the three crates and read no file, clock or environment

27. **`bindings.ts` carries the names**
   - test

28. **The two copies of `contracts.py` are the same byte for byte**
   - test, passes on empty code: the two stubs are the same file, and import nothing outside the standard library

29. **The development paths of section 8 are named once**, in Rust and Python, as text
    relative to the top of the tree: `data/sources`, `data/work`, `data/order.tsv`,
    `data/texts`, `data/clips`, `data/build`, `data/speech`. The two languages agree.
   - test

30. **An error that crosses a boundary is made the same way in Python**: `boundary_error`
    returns a record of `code`, `message` and `detail`, which the crate reads.
   - test
