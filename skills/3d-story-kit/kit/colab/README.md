# Expressive voices

Made on this machine with `npm run act` (`python3 tools/act.py script.txt`), or in Google Colab.

## In Google Colab

[Open the notebook in Colab](https://colab.research.google.com/github/Ravinnpawar/3d-story-kit/blob/main/skills/3d-story-kit/kit/colab/cartoon_voices.ipynb). It needs a Google account and runs on Colab's free T4 GPU, when one is available.

Languages: Hindi (`hi`), Marathi (`mr`), English (`en`), Assamese (`as`), Bengali (`bn`), Gujarati (`gu`), Kannada (`kn`), Malayalam (`ml`), Odia (`or`), Punjabi (`pa`), Tamil (`ta`), Telugu (`te`).

## Script
```
mirchi = Charvi hi pitch=3

mirchi: [excited] रुको! मुझे किसी एनिमेटर ने नहीं बनाया!
pause 1
```
A speaker is `name = Voice language`, with `pitch=` in semitones if you like.

## Voices a listener has approved
| Voice | Good for |
|---|---|
| Charvi, `pitch=3`, `[excited]` | small, lively cartoon character (Hindi) |
| Ritvik | bossy man (Hindi) |
| Nakul, `pitch=3` | small boy character (Marathi) |
| Malini | aunty or grandmother (Marathi) |

Others to try. Women: Ahana (bright), Vaidehi (calm), Jahnavi (warm). Men: Anirban, Vasant (steady narrators), Siddhant (clear), Satvik (warm). Hindi only: Abhay, Akshat, Shaunak, Nivedita, Ishwari, Vrinda, Tanushree.

## What makes a line sound right
- Four words or more. One- and two-word lines go wrong most often: write "सुनो! अठारह डॉलर निकालो, अभी के अभी!", not "अठारह डॉलर... निकालो!".
- No "..." in the middle of a line. Use a comma.
- `[excited]` works well. `[laughs]`, `[whispers]`, `[sighs]` and `[sad]` do not work every time, so listen before you use them.
- Write every word in the language's own letters, numbers as words.
- Only one line wrong? Keep the good take and pick another take for that line.

## A ZIP from Colab
`python3 tools/voice.py voice.zip 2` uses take 2. `python3 tools/voice.py voice.zip 2,1,1,3` picks a take for each line.
