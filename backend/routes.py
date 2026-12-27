import json
import os
from bson import json_util
from flask import jsonify, request
from pymongo import MongoClient
from pymongo.results import InsertOneResult
from . import app


def parse_json(data):
    return json.loads(json_util.dumps(data))


host = os.environ.get("MONGODB_SERVICE", "localhost")
username = os.environ.get("MONGODB_USERNAME", "root")
password = os.environ.get("MONGODB_PASSWORD", "")
client = MongoClient(f"mongodb://{username}:{password}@{host}:27017")
db = client.songs
@app.route("/health")
def healthz():
    return jsonify(dict(status="OK")), 200


@app.route("/count")
def count():
    """return length of data"""
    count = db.songs.count_documents({})
    return {"count": count}, 200


@app.route("/song", methods=["GET"])
def songs():
    results = list(db.songs.find({}))
    return {"songs": parse_json(results)}, 200


@app.route("/song/<int:id>", methods=["GET"])
def get_song_by_id(id):
    song = db.songs.find_one({"id": id})
    if not song:
        return {"message": f"song with id {id} not found"}, 404
    return parse_json(song), 200


@app.route("/song", methods=["POST"])
def create_song():
    song_in = request.json
    song = db.songs.find_one({"id": song_in["id"]})
    if song:
        return {
            "Message": f"song with id {song_in['id']} already present"
        }, 302
    insert_id: InsertOneResult = db.songs.insert_one(song_in)
    return {"inserted id": parse_json(insert_id.inserted_id)}, 201


@app.route("/song/<int:id>", methods=["PUT"])
def update_song(id):
    song_in = request.json
    song = db.songs.find_one({"id": id})
    if song is None:
        return {"message": "song not found"}, 404
    updated_data = {"$set": song_in}
    result = db.songs.update_one({"id": id}, updated_data)
    if result.modified_count == 0:
        return {"message": "song found, but nothing updated"}, 200
    return parse_json(db.songs.find_one({"id": id})), 201


@app.route("/song/<int:id>", methods=["DELETE"])
def delete_song(id):
    result = db.songs.delete_one({"id": id})
    if result.deleted_count == 0:
        return {"message": "song not found"}, 404
    return "", 204