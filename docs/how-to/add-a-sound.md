# Add a sound

To add a sound, you need `ffmpeg`, access to the team's fal.ai account and the tools of this
repository (`mise install`, then `just setup`).

1. Read the terms of the service. This repository is public, so they must let anyone share the sound as a
   file of its own. Stable Audio 3 and Mirelo do. The sound effects of ElevenLabs do not.
2. Copy a recipe of a similar sound in `recipes/sounds/` and rename it.
3. Write the prompt, the settings, the licence and the link to the terms.
4. Make up to four tries. Save them in `output/`, which git ignores.
5. Remove the silence before and after the sound.
6. For a sound that repeats, blend its end into its start, and set `loop = true`.
7. For an engine loop, measure its speed and write it as `rpm`. The services miss the speed that you ask for.
8. A person listens and chooses one try.
9. Convert the chosen try:

   ```sh
   ffmpeg -i output/rain-2.wav -map_metadata -1 -c:a libvorbis -q:a 4 sounds/rain.ogg
   ```

10. Run `just recipes`, then open a pull request with the recipe and the sound.

Related: [the recipe formats](../reference/recipes.md).
