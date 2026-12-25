fn main() {
    let mut reader = csv::Reader::from_reader(std::io::stdin().lock());
    let column = reader.headers().unwrap().iter().position(|name| name == "id").unwrap();
    let mut record = csv::StringRecord::new();
    let mut sum: u64 = 0;
    while reader.read_record(&mut record).unwrap() {
        sum += record[column].parse::<u64>().unwrap();
    }
    println!("{sum}");
}
