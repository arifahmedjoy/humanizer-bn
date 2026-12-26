# Test results

## sonnet

- Preference over 48 texts: skill better on 25, plain model better on 10, even on 13; sign test p = 0.017.
- Judge verdicts: skill 120, plain 72, tie 0; same verdict after swapping order 79%.
- Outputs flagged for a meaning or grammar error: skill 2.6%, plain 0.0%; difference 95% interval +0.5% to +5.7%.
- Natural texts left exactly as written, with skill: 30/32 (ignoring punctuation and spacing: 30/32).
- Natural texts left exactly as written, without skill: 2/32 (ignoring punctuation and spacing: 2/32).
- Legal lines with no চলিত form left, with skill: 6/12.
- Legal lines with no চলিত form left, without skill: 2/12.
- Cost per request, with skill: 10,493 input tokens, 124 output, US$0.0054, 9.6 s.
- Cost per request, without skill: 3,033 input tokens, 102 output, US$0.0045, 9.7 s.

## haiku

- Preference over 48 texts: skill better on 22, plain model better on 19, even on 7; sign test p = 0.755.
- Judge verdicts: skill 50, plain 45, tie 1; same verdict after swapping order 83%.
- Outputs flagged for a meaning or grammar error: skill 18.8%, plain 27.1%; difference 95% interval -22.9% to +6.2%.
- Natural texts left exactly as written, with skill: 0/16 (ignoring punctuation and spacing: 0/16).
- Natural texts left exactly as written, without skill: 0/16 (ignoring punctuation and spacing: 1/16).
- Legal lines with no চলিত form left, with skill: 1/6.
- Legal lines with no চলিত form left, without skill: 1/6.
- Cost per request, with skill: 10,914 input tokens, 95 output, US$0.0004, 6.9 s.
- Cost per request, without skill: 3,453 input tokens, 109 output, US$0.0003, 7.2 s.
