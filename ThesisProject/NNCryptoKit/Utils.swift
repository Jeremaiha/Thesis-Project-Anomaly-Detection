//
//  Utils.swift
//  TinyYOLO-NNGraph
//
//  Created by German Shiklov on 17/08/2019.
//  Copyright © 2019 MachineThink. All rights reserved.
//

import Foundation
import GameplayKit


public class UtilsProvider {
    
    public static let shared = UtilsProvider()
    
    private init() {}
    
    func generateData(batchSize: UInt, messageLength: UInt, keyLength: UInt) -> ([Int], [Int]) {
        var result: ([Int], [Int]) = ([], [])
        let shuffledD20 = GKShuffledDistribution.d20()
        
        for _ in 0...messageLength {
            result.0.append(self.mapRandomNumbers(number: shuffledD20.nextInt()%2))
//            print("\(result.0.last)")
        }
        
        for _ in 0...keyLength {
            result.1.append(self.mapRandomNumbers(number: shuffledD20.nextInt()%2))
//            print("\(result.1.last)")
        }
        
        return result
    }
    
    func initRandomWeights(_ length: Int) -> [Float] {
        var result: [Float] = []
        for i in 0..<length {
            result.append(Float(2*drand48() - 1))            
        }
        return result
    }
        
    
    // Xavier Initialization -

    func initXavierWeights_f16(_ length: Int) -> [Float] {
        
        var result = self.initXavierWeights_Sigmoid(length)
        
//        var result16 = float32to16(&result, count: result.count)
//
//        let finalResult = float16to32(&result16,
//                                      count: result16.count)
//            .map { (current: Float) -> Float in
//            var result = current * 10000
//            var intResult = NSInteger(result)
//            var final = Float(intResult) / 10000
//            return final
//        }
        return result
//        return result16
    }
    
    func initXavierWeights_Sigmoid(_ length: Int) -> [Float] {
        var result: [Float] = []
       
        let mean = 0.0
        let standardDeviation = sqrt(1.0/Double(length))
        let gaussianDistribution = Distributions.Normal(m: mean, v: standardDeviation)
                
        for _ in 0...length-1 {
            let val = Float(gaussianDistribution.random())
            print(val)
            result.append(val)
        }
        
        return result
    }
    
    private func mapRandomNumbers(number: Int) -> Int {
        return (number == 0) ? -1 : 1
    }
    
}



public extension DispatchQueue {
    /*   Literal        Type     Value

         #file          String   The name of the file in which it appears.
         #line          Int      The line number on which it appears.
         #column        Int      The column number in which it begins.
         #function      String   The name of the declaration in which it appears.     
     */
    
    private static var _onceTracker = [String]()

    public class func once(file: String = #file,
                           function: String = #function,
                           line: Int = #line,
                           block: () -> Void) {
        let token = "\(file):\(function):\(line)"
        once(token: token, block: block)
    }

    /**
     Executes a block of code, associated with a unique token, only once.  The code is thread safe and will
     only execute the code once even in the presence of multithreaded calls.

     - parameter token: A unique reverse DNS style name such as com.vectorform.<name> or a GUID
     - parameter block: Block to execute once
     */
    public class func once(token: String,
                           block: () -> Void) {
        objc_sync_enter(self)
        defer { objc_sync_exit(self) }

        guard !_onceTracker.contains(token) else { return }

        _onceTracker.append(token)
        block()
    }
}
