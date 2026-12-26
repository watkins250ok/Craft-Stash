import re
with open('app/src/main/java/com/example/ui/ideas/IdeasScreen.kt', 'r') as f:
    text = f.read()

# 3. Clean up the masonry and thumbnail cards to remove the buttons
start = text.find('fun GalleryThumbnailCard(')
end = text.find('fun GalleryMasonryCard(')
text = text[:start] + '''fun GalleryThumbnailCard(
    item: InspirationGalleryItemEntity,
    onClick: () -> Unit,
    modifier: Modifier = Modifier
) {
    Card(
        shape = RoundedCornerShape(10.dp),
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.5f)),
        modifier = modifier
            .fillMaxWidth()
            .aspectRatio(1f)
            .clickable(onClick = onClick)
    ) {
        Box(modifier = Modifier.fillMaxSize()) {
            CraftPhotoThumbnail(photoUri = item.photoUri, modifier = Modifier.fillMaxSize())
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
''' + text[end:]

start = text.find('fun GalleryMasonryCard(')
end = text.find('fun InspirationSourceCard(')

text = text[:start] + '''fun GalleryMasonryCard(
    item: InspirationGalleryItemEntity,
    onClick: () -> Unit,
    modifier: Modifier = Modifier
) {
    Card(
        shape = RoundedCornerShape(12.dp),
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.5f)),
        modifier = modifier.fillMaxWidth().clickable(onClick = onClick)
    ) {
        Column {
            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .height(200.dp)
            ) {
                CraftPhotoThumbnail(photoUri = item.photoUri, modifier = Modifier.fillMaxSize())
            }

            Column(modifier = Modifier.padding(10.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                if (item.notes.isNotBlank()) {
                    Text(
                        text = item.notes,
                        style = MaterialTheme.typography.bodySmall,
                        maxLines = 3,
                        overflow = TextOverflow.Ellipsis
                    )
                }

                if (item.sourceUrl.isNotBlank()) {
                    Text(
                        text = item.sourceUrl,
                        style = MaterialTheme.typography.labelSmall,
                        color = MaterialTheme.colorScheme.primary,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis
                    )
                }

                if (item.tags.isNotBlank()) {
                    FlowRow(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(4.dp)
                    ) {
                        item.tags.split(",").map { it.trim() }.filter { it.isNotBlank() }.forEach { tag ->
                            CraftTagChip(tag)
                        }
                    }
                }
            }
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
''' + text[end:]

# 4. In the main screen, update the onClick for the cards
text = text.replace('onConvertToProject = {\n                                                        viewModel.prepareProjectFromGallery(item)\n                                                        onNavigateToAddProject()\n                                                    },\n                                                    onDelete = { viewModel.deleteGalleryItem(item) }', 'onClick = { viewingGalleryItem = item }')

with open('app/src/main/java/com/example/ui/ideas/IdeasScreen.kt', 'w') as f:
    f.write(text)
