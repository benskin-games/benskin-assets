# Publish the meshes

The game downloads the clean meshes from a release of this repository. To publish one, you need
write access to the repository.

1. Merge the new meshes and their recipes into `main`.
2. Open the `publish meshes` workflow under Actions and choose "Run workflow" on `main`.
3. Write a version that does not exist yet, such as `0.1.0`.
4. Open the release and check that it holds each mesh, `SHA256SUMS` and `LICENCES.md`.
5. In the game repository, set the new version and the SHA-256 of each mesh in `assets.json`.

To see the files of a release before you publish it, run `just meshes`, then `just pack`. They are
in `output/meshes/`, which git ignores.

Related: [clean a mesh](clean-a-mesh.md).
