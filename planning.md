# FitFindr — planning.md

> Complete this document before writing any implementation code.
> Your spec and agent diagram are what you'll use to direct AI tools (Claude, Copilot, etc.) to generate your implementation — the more specific they are, the more useful the generated code will be.
> Your planning.md will be reviewed as part of your submission.
> Update it before starting any stretch features.

---

## Tools

List every tool your agent will use. For each tool, fill in all four fields.
You must have at least 3 tools. The three required tools are listed — add any additional tools below them.

### Tool 1: search_listings

**What it does:**
search_listings will search the mock listing dataset for items(clothing pieces) that match the description(accept optional size and  max price). Returns a ranked list of matching dicts sorted by keyword relevance.


**Input parameters:**
Ans:
- `description` (str): Key words that are relevant to the user request e.g ("vintage","navy-blue","open-toe shoes")
- `size` (str): Size is a string to filter by, or None to skip the process entirely. Size out put must be case-sensitive for example (e.g., "M" matches "S/M" meaning partial answers should also match a string that appears in other listing's).
- `max_price` (float): Maximum price is an input for user to create a limit on the price, if price is not given ignore this and showing all listings.


**What it returns:**
 Returns a list of matching dicts, sorted by relevance to the user (best or most relevant match first).

Returns an empty list, [] if nothing matches — does NOT raise an exception.

e.g. [
    {
        "id": 3,
        "title": "Vintage Graphic Tee - Band Logo",
        "price": 18.0,
        "size": "M",
        "style_tags": ["vintage", "grunge"]
    },
    {
        "id": 11,
        "title": "Graphic Tee",
        "description": "Floral Print"
        "price": 12.0,
        "size": "S/M",
        "style_tags": ["cottagecore"]
    }
]


**What happens if it fails or returns nothing:**
If not listings match the given keywords, return an empty list.
[]
---

### Tool 2: suggest_outfit
Given a thrifted item and the user's wardrobe, this tool asks the LLM to suggest how the item could be worn — naming a specific wardrobe piece if the wardrobe has items, or giving general styling advice if it's empty.

**Input parameters:**
- `new_item` (dict): represents the listing dict for the new thrifted item the user is interested in.
- `wardrobe` (dict): a dict containing an items key, whose value is a list of the user's existing wardrobe item dicts. May be empty.

**What it returns:**
Output/Returns: A non-empty string containing the outfit suggestion — either a specific combo using wardrobe pieces, or general styling advice if the wardrobe is empty.
 
**What happens if it fails or returns nothing:**


if the wardrobe dict is empty, offer the user general styling advice for the interested item. 
When input is empty do not raise an exception or return an empty string.

---

### Tool 3: create_fit_card

**What it does:**

This tool turns an outfit suggestion into a short, easy to read, shareable caption. It should match the the kind of gen-z thing someone would post alongside an OOTD photo.

**Input parameters:**
- `outfit` (str): the outfit suggestion string returned by suggest_outfit(), describing how the item pairs with the user's wardrobe.
- `new_item` (dict): a dict containing the raw field elements for that item such as id, price, title, size, brand, outfit vibe

**What it returns:**
 It writes a 2-4 sentence string for a title card caption using the outfit and item it was given.

**What happens if it fails or returns nothing:**
If outfit is empty or missing, return a short descriptive error message string — do NOT raise an exception!
---

### Additional Tools (if any)

<!-- Copy the block above for any tools beyond the required three -->

---

## Planning Loop

**How does your agent decide which tool to call next?**

The agent should use the tools in a sequence, it is important it reviews the result before deciding to advance to another 1 of 3 tools. After search_listings runs, the agent checks if the results is empty. If the search_results is empty the agent should set session["error"] as an out telling the user nothing matched and promptly stops, it will not call suggested_outfit or create_fit_card.

If results do exist, the agents picks the top result as selected_item and calles suggested_outfit. After the tool returns the agent should review that it's not empty before calling create_fit_card with the selected item. The loop ends once fit_card has set a message or an error has stopped the loop early. 

---

## State Management

**How does information from one tool get passed to the next?**
The session dict is created once at the start of each interaction and gets updated as each tool finishes. search_results and selected_item get filled in after search_listings runs, outfit_suggestion gets filled in after suggest_outfit runs using that same selected_item, and fit_card gets filled in last using both outfit_suggestion and selected_item. Because everything is stored in this one dict, later tools should never require the  user to re-type anything since everything is used from the first session.

---

## Error Handling

For each tool, describe the specific failure mode you're handling and what the agent does in response.

| Tool | Failure mode | Agent response |
|------|-------------|----------------|
| search_listings | No results match the query |The agent sets session["error"] to a message telling the user no matches were found and suggests tuning their filters (size or price), then stops without calling the next tools.|

| suggest_outfit | Wardrobe is empty | The agent will still respond back — general styling advice instead of a specific combo — so it continues normally to create_fit_card.|
| create_fit_card | Outfit input is missing or incomplete | The tool returns a short error message string instead of a caption, and the agent shows that message to the user instead of crashing.|

---

## Architecture

<!-- Draw a diagram of your agent showing how the components connect:
     User input → Planning Loop → Tools (search_listings, suggest_outfit, create_fit_card)
                                                                          ↕
                                                                   State / Session
     Show what triggers each tool, how state flows between them, and where error paths branch off.
     Use ASCII art or a Mermaid diagram (https://mermaid.js.org/syntax/flowchart.html).
     Do NOT embed an image — graders need to read your diagram directly in the file;
     an embedded image or screenshot cannot be evaluated.
     You'll share this diagram with an AI tool when asking it to implement
     the planning loop and each individual tool. -->

     """

User query
    │
    ▼
Planning Loop ──────────────────────────────────────────────┐
    │                                                        │
    ├─► search_listings(description, size, max_price)        │
    │       │ results=[]                                     │
    │       ├──► [ERROR] "No listings found..." → return     │
    │       │                                                │
    │       │ results=[item, ...]                            │
    │       ▼                                                │
    │   Session: selected_item = results[0]                  │
    │       │                                                │
    ├─► suggest_outfit(selected_item, wardrobe)               │
    │       │                                                │
    │   Session: outfit_suggestion = "..."                    │
    │       │                                                │
    └─► create_fit_card(outfit_suggestion, selected_item)     │
            │                                                │
        Session: fit_card = "..."                             │
            │                                                └─ error path returns here
            ▼
        Return session

     """

---

## AI Tool Plan

<!-- For each part of the implementation below, describe:
     - Which AI tool you plan to use (Claude, Copilot, ChatGPT, etc.)
     - What you'll give it as input (which sections of this planning.md, your agent diagram)
     - What you expect it to produce
     - How you'll verify the output matches your spec before moving on

     "I'll use AI to help me code" is not a plan.
     "I'll give Claude my Tool 1 spec (inputs, return value, failure mode) and ask it to implement
     search_listings() using load_listings() from the data loader — then test it against 3 queries
     before trusting it" is a plan. -->

**Milestone 3 — Individual tool implementations:**
I'll use Claude giving it the tools we made [search_listings...] and the spec blocks from the planning.md as it implement each function inside of the tools.py using load_listings() for search and the Groq clinet for the LLM portions. Before running each one make sure the generated code matches the parameters we defined and handles the failure of the described cases. 

**Milestone 4 — Planning loop and state management:**
I'll give Claude my Architecture diagram plus the Planning Loop and State Management sections from planning.md, and ask it to implement run_agent() in agent.py following the TODO steps. I'll check that the generated code branches on the search_listings result, stores values in the session dict, and doesn't call all three tools unconditionally before running it.
---

## A Complete Interaction (Step by Step)

Write out what a full user interaction looks like from start to finish — tool call by tool call. Use a specific example query.

**Example user query:** "I'm looking for a vintage graphic tee under $30. I mostly wear baggy jeans and chunky sneakers. What's out there and how would I style it?"

**Step 1:**
The agent uses the LLM to parse the query into structured parameters.
- Extracted: `description = "vintage graphic tee"`, `size = null`, `max_price = 30.0`
- Then calls `search_listings("vintage graphic tee", size=None, max_price=30.0)`
- Returns 3 matches sorted by relevance; top result is `"Vintage Graphic Tee — Band Logo"` at $18.00.

**Step 2:**
The agent picks `results[0]` as `selected_item` and calls `suggest_outfit(selected_item, wardrobe)`.
- Wardrobe is non-empty, so the LLM is prompted with the item details and the 10 wardrobe pieces.
- Returns: "Pair the band tee with your baggy straight-leg dark-wash jeans and chunky white sneakers for a classic vintage streetwear look. Add the black crossbody bag to keep it casual."

**Step 3:**
The agent calls `create_fit_card(outfit_suggestion, selected_item)` with the suggestion from Step 2.
- LLM generates a short caption at temperature 0.9 for variation.
- Returns: "found this $18 band tee on depop and i literally cannot stop wearing it 🖤 styled it with my baggy dark-wash jeans and chunky sneakers and it's giving everything. vintage graphic tees are the move, no notes."

**Final output to user:**
- **Top listing panel:** Title, price ($18.00), size, condition, colors, style tags, platform, and description of the Vintage Graphic Tee.
- **Outfit idea panel:** The specific outfit combo referencing named wardrobe pieces.
- **Fit card panel:** The casual 2–3 sentence OOTD caption ready to copy and post.
