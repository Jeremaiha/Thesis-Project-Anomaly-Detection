//
//  Config.swift
//  TinyYOLO-NNGraph
//
//  Created by German Shiklov on 17/08/2019.
//  Copyright © 2019 MachineThink. All rights reserved.
//

import Foundation

public class ConfigProvider {
    
    var filters: [Array<Float>]
    
    var messageLength: Int = 16
    var keyLength:     Int = 16
    var batchSize:     Int = 512
    var epochCount:    Int = 60
    var learningRate:  Double = 0.0008

    init() {
        self.messageLength = 16
        self.keyLength     = 16
        self.batchSize     = 512
        self.epochCount    = 60
        self.learningRate  = 0.0008
        
        self.filters = [
            [-1, 1, -1],
            [2, 2, 4],
            [1, 4, 4],
            [1, 4, 1]
        ]
    }
    
}
