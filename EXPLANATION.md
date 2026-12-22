# Application overview

## Training flow

1. The learner enters a name or uses the server microphone.
2. The app restores saved progress for that name when available.
3. A typed or recognized reflection is added to the conversation.
4. The retrieval engine searches the local HVAC document index for context.
5. The mentor requests a concise Socratic response from OpenAI.
6. The app displays the response and saves the learner's progress.

## Progress

Each reflection adds 10 XP. The interface displays milestones at 5 and 15 reflections. The rank changes to Intermediate at 10 reflections and Expert at 25. These labels track activity in the lab and do not represent professional certification.

## Components

The Streamlit app manages session state and the interface. The retrieval engine uses LangChain, sentence embeddings and Chroma. Voice input runs on the server through SpeechRecognition and Google recognition. Browser speech synthesis reads mentor responses aloud.

The index is stored in `data/chromadb` and reused while the documents and indexing settings remain unchanged. Restart the app after changing reference documents to select the updated index. Older indexes remain on disk. Learner progress is stored in `user_history.json` on the server.
