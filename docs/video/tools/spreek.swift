import AVFoundation
let a = CommandLine.arguments
let synth = AVSpeechSynthesizer()
let u = AVSpeechUtterance(string: a[2])
guard let v = AVSpeechSynthesisVoice.speechVoices().first(where: { $0.identifier.contains(a[1]) }) else { print("stem niet gevonden"); exit(1) }
u.voice = v
var file: AVAudioFile?
var finished = false
synth.write(u) { buf in
    guard let pcm = buf as? AVAudioPCMBuffer else { return }
    if pcm.frameLength == 0 { finished = true; return }
    if file == nil { file = try! AVAudioFile(forWriting: URL(fileURLWithPath: a[3]), settings: pcm.format.settings, commonFormat: pcm.format.commonFormat, interleaved: pcm.format.isInterleaved) }
    try! file!.write(from: pcm)
}
let end = Date().addingTimeInterval(60)
while !finished && Date() < end { RunLoop.main.run(until: Date().addingTimeInterval(0.1)) }
print(finished ? "klaar: \(v.name)" : "time-out")
