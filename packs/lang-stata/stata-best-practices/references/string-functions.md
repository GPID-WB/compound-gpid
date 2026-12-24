# String Functions in Stata

## String Basics

- `str1` to `str2045`: Fixed-length strings
- `strL`: Variable-length strings (up to 2 billion characters)

```stata
gen str20 name = "John Doe"
gen strL description = "Long text..."
ds, has(type string)         // Identify all string variables
```

---

## Extraction and Position Functions

### substr(s, n1, n2) - Extract Substring
```stata
display substr("Hello World", 1, 5)     // "Hello"
display substr("Hello World", 7, .)     // "World" (to end)
display substr("Hello World", -5, 5)    // "World" (from end)

gen area_code = substr(phone, 1, 3)
gen first_name = substr(full_name, 1, strpos(full_name, " ") - 1)
```

### strpos(s1, s2) - Find First Occurrence (0 if not found)
```stata
gen has_keyword = (strpos(text, "important") > 0)
gen domain = substr(email, strpos(email, "@") + 1, .) if strpos(email,"@")

// Parse delimited data
gen comma_pos = strpos(data, ",")
gen field1 = substr(data, 1, comma_pos - 1) if comma_pos
gen field2 = substr(data, comma_pos + 1, .) if comma_pos
```

### strrpos(s1, s2) - Find Last Occurrence
```stata
gen last_name = substr(full_name, strrpos(full_name, " ") + 1, .)
gen filename = substr(filepath, strrpos(filepath, "/") + 1, .)
```

### strlen(s) - String Length (in bytes)
```stata
gen valid_zip = regexm(zipcode, "^[0-9]{5}$")
count if strlen(name) == 0         // Empty names
```

### indexnot(s1, s2) - First Character Not in s2
```stata
display indexnot("000123", "0")   // 4
gen trimmed = substr(code, indexnot(code, "0"), .)  // Trim leading zeros
```

---

## Replacement Functions

### subinstr(s1, s2, s3, n) - Replace Substring
`n` = number of replacements (`.` for all)

```stata
gen cleaned = subinstr(text, "$", "", .)         // Remove all $
replace price = subinstr(price, ",", "", .)      // Remove commas
gen no_spaces = subinstr(text, " ", "", .)
```

### subinword(s1, s2, s3, n) - Replace Complete Words Only
```stata
display subinword("chev chevette", "chev", "chevrolet", .)
// "chevrolet chevette" -- won't match partial words
```

---

## Case Conversion

```stata
replace state = strupper(state)              // UPPERCASE
replace email = strlower(email)              // lowercase
replace name = strproper(name)               // Proper Case

// Case-insensitive comparison
gen match = (strlower(text1) == strlower(text2))
```

---

## Regular Expressions

### regexm(s, re) - Match (returns 1/0)
```stata
gen has_number = regexm(text, "[0-9]")
gen valid_email = regexm(email, "^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")
gen is_phone = regexm(text, "^\([0-9]{3}\) [0-9]{3}-[0-9]{4}$")
gen is_zip = regexm(zipcode, "^[0-9]{5}(-[0-9]{4})?$")
gen is_url = regexm(text, "^https?://")
```

### regexr(s, re, replacement) - Replace First Match
```stata
gen clean = regexr(text, "[0-9]+", "")              // Remove first number group
gen alpha_only = ustrregexra(text, "[^a-zA-Z ]", "")     // Remove non-alpha
replace text = regexr(text, "^ +", "")              // Leading spaces
replace text = regexr(text, " +$", "")              // Trailing spaces
```

### regexs(n) - Extract Captured Groups (after regexm)
```stata
// Match again in each expression. regexs() reads the last match.
gen area_code = regexs(1) if regexm(phone, "^\(([0-9]{3})\)")
gen last_name = regexs(1) if regexm(name, "^([^,]+), ([^,]+)$")
gen first_name = regexs(2) if regexm(name, "^([^,]+), ([^,]+)$")
gen double number = real(regexs(1)) if regexm(text, "([0-9]+)")
```

---

## Trimming Functions

```stata
replace text = trim(stritrim(text))
```

---

## Parsing Functions

### word(s, n) - Extract Word by Position
```stata
gen first_name = word(full_name, 1)
gen last_name = word(full_name, -1)      // Last word
gen middle = word(full_name, 2) if wordcount(full_name) >= 3
```

### wordcount(s) - Count Words
```stata
gen num_words = wordcount(description)
keep if wordcount(comment) >= 5
```

### split - Split String into Variables
```stata
split full_name                          // By spaces: full_name1, full_name2...
split phone, parse("-")                  // By delimiter
split date_str, parse("/") generate(d)   // Custom variable names
```

### tokenize - Parse into Local Macros
```stata
tokenize "one two three"
display "`1'"    // one
display "`2'"    // two

tokenize "apple,banana,cherry", parse(",")
display "`1'"    // apple
display "`3'"    // banana (delimiters are tokens too)
```

---

## String/Number Conversion

### real(s) - String to Number (missing if fails)
```stata
gen price_num = real(price_str)
count if missing(real(price_str))  // Count non-numeric values (empty ones included)
```

### string(n [, format]) - Number to String
```stata
gen id_str = string(id)
gen price_str = string(price, "%9.2f")
gen id_padded = string(id, "%05.0f")           // Zero-padded
gen pct_str = string(pct * 100, "%5.1f") + "%"
```

### destring / tostring - Batch Conversion
```stata
destring price, ignore("$,") replace
confirm numeric variable price
tostring id, format(%05.0f) replace
```

### encode / decode - With Value Labels
```stata
encode color, generate(color_num)   // String -> labeled numeric (alphabetical codes)
decode color_num, generate(color_str)  // Labeled numeric -> string
```

---

## Unicode String Functions

Use `ustr*` functions for international text (multi-byte characters). Standard functions operate on bytes; Unicode functions operate on characters.

```stata
display strlen(ustrunescape("cafe\u0301"))    // 6 bytes
display ustrlen(ustrunescape("cafe\u0301"))   // 5 code points
```

See `help string_functions` for Unicode functions.

---

## Practical Recipes

### Clean Currency Data
```stata
replace price = subinstr(price, "$", "", .)
replace price = subinstr(price, ",", "", .)
destring price, replace
```

### Handle Negative Numbers in Parentheses
```stata
gen is_negative = (strpos(amount, "(") > 0)
replace amount = subinstr(amount, "(", "", .)
replace amount = subinstr(amount, ")", "", .)
destring amount, replace
replace amount = -amount if is_negative
```

### Clean Phone Numbers to Standard Format
```stata
replace phone = subinstr(phone, "(", "", .)
replace phone = subinstr(phone, ")", "", .)
replace phone = subinstr(phone, "-", "", .)
replace phone = subinstr(phone, " ", "", .)
gen phone_formatted = "(" + substr(phone,1,3) + ") " + substr(phone,4,3) + "-" + substr(phone,7,4)
```

### Standardize Survey Responses
```stata
replace response = strlower(trim(response))
replace response = "yes" if inlist(response, "y", "yes", "yeah", "yep")
replace response = "no" if inlist(response, "n", "no", "nope")
```

### Create Matching Keys
```stata
gen match_key = strlower(trim(name))
replace match_key = subinstr(match_key, " ", "", .)
replace match_key = subinstr(match_key, ".", "", .)
replace match_key = subinstr(match_key, ",", "", .)
```

### Extract Dates from Text
```stata
gen date = date(regexs(1), "MDY") if regexm(text, "([0-9]{1,2}/[0-9]{1,2}/[0-9]{4})")
format date %td
```

### Replace Missing Indicators
```stata
replace text = "" if inlist(strlower(trim(text)), "na", "n/a", "missing", ".", "null")
```

### Batch Operations on All String Variables
```stata
// Limit changes to fields where repeated spaces carry no meaning.
foreach var of varlist name description {
    quietly replace `var' = trim(stritrim(`var'))
}
```

### Keyword-Based Categorization
```stata
gen category = ""
replace category = "tech" if regexm(strlower(text), "computer|software|digital")
replace category = "health" if regexm(strlower(text), "medical|health|hospital")
replace category = "finance" if regexm(strlower(text), "bank|finance|investment")
```
