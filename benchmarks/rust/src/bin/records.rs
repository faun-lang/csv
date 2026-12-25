use std::io::Read;

#[derive(serde::Deserialize)]
struct Trip {
    id: u64,
    city: String,
    note: String,
    distance: f64,
    riders: Option<u64>,
}

fn main() {
    let mut text = String::new();
    std::io::stdin().read_to_string(&mut text).unwrap();
    let trips: Vec<Trip> = csv::Reader::from_reader(text.as_bytes())
        .deserialize()
        .collect::<Result<_, _>>()
        .unwrap();
    let names: usize = trips.iter().map(|trip| trip.city.len() + trip.note.len()).sum();
    let numbers: u64 = trips.iter().map(|trip| trip.id + trip.riders.unwrap_or(0)).sum();
    let distance: f64 = trips.iter().map(|trip| trip.distance).fold(0.0, |sum, one| sum + one);
    println!("({names}, {numbers}, {distance:?})");
}
