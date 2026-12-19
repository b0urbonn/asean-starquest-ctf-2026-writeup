# Bastion Sentinel

- **Category:** Reverse Engineering
- **Result:** Solved

## Walkthrough

The ELF wanted a key like `AUTH-####-####-####` and contained no useful strings. That combination means state machine.

1. Triage `bastion_agent`: key format plus no strings means DFA validation, not a string compare.
2. Reverse the validation function and extract the transition table (state + character -> next state).
3. Walk the machine to the unique accepting path instead of brute-forcing 10^12 keys: `AUTH-7731-9842-8819`.
4. Run the binary with that key; it accepts and prints the payload.

## Why it works

A DFA accepts exactly the strings that walk it to an accept state. Extracting the table turns a huge keyspace into a graph walk.

## PoC

Script: [`poc.py`](poc.py)

Usage: `python3 poc.py ./bastion_agent`

## Flag

`AJCCBC{b4st10n_st4t3_m4ch1n3-4d0fbd3cb08e31d445f5f3a8fa8ba8fb}`

## Lesson learned

Format plus no strings equals state machine. Extract the table, walk the graph.
