# auth queries
CREATE_USER = "INSERT INTO users (name, username, password) VALUES (?, ?, ?)"
GET_USER_BY_USERNAME = "SELECT * FROM users WHERE username = ?"

# vocabulary queries
INSERT_VOCABULARY = "INSERT INTO vocabularies (word, note, mastered, meaning) VALUES (?, ?, ?, ?)"
SELECT_ALL_VOCABULARIES = "SELECT * FROM vocabula"
SELECT_VOCABULARY_BY_ID = "SELECT * FROM vocabularies WHERE id = ?"
SELECT_MASTERED_VOCABULARIES = "SELECT * FROM vocabularies WHERE mastered = 1"
SELECT_UNMASTERED_VOCABULARIES = "SELECT * FROM vocabularies WHERE mastered = 0"
UPDATE_VOCABULARY = "UPDATE vocabularies SET note = ?, mastered = ? WHERE id = ?"
DELETE_VOCABULARY = "DELETE FROM vocabularies WHERE id = ?"