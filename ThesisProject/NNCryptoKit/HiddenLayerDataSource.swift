//
//  HiddenLayerDataSource.swift
//  TinyYOLO-NNGraph
//
//  Created by German Shiklov on 09/11/2019.
//  Copyright © 2019 MachineThink. All rights reserved.
//

import Foundation
import MetalPerformanceShaders


class HiddenLayerDataSource: NSObject, MPSCNNConvolutionDataSource {
    let name: String
    let kernelWidth: Int
    let kernelHeight: Int
    let inputFeatureChannels: Int
    let outputFeatureChannels: Int
    
    var predefinedWeights: [Float]?
    
    var data: Data?
    var biasVector: [Float]?
    
    init(_ name: String, data: [Float], _ inputFeatureChannels: Int, _ outputFeatureChannels: Int) {
        self.name = name
        self.kernelWidth = data.count // will be 3
        self.kernelHeight = 1
        self.inputFeatureChannels = inputFeatureChannels
        self.outputFeatureChannels = outputFeatureChannels
        
                
        self.predefinedWeights = data
//        var values = UtilsProvider.shared.initXavierWeights_Sigmoid(inputFeatureChannels)
//
//        self.biasVector = values
    }
    
    func descriptor() -> MPSCNNConvolutionDescriptor {
        let desc = MPSCNNConvolutionDescriptor(kernelWidth: kernelWidth,
                                               kernelHeight: kernelHeight,
                                               inputFeatureChannels: inputFeatureChannels,
                                               outputFeatureChannels: outputFeatureChannels)
        desc.strideInPixelsX = 1 // default value is 1
        
        return desc
    }
    
    func weights() -> UnsafeMutableRawPointer {
        return UnsafeMutableRawPointer(mutating: (data! as NSData).bytes)
    }
    
    func biasTerms() -> UnsafeMutablePointer<Float>? { // empty bias
        let biasVector = [Float](repeating: 0, count: inputFeatureChannels)
        let pointer: UnsafeMutablePointer = UnsafeMutablePointer(mutating: biasVector)
        return pointer
    }
    
    func load() -> Bool {
        let length = self.inputFeatureChannels
        
        guard var weights = self.predefinedWeights else { return false }
        self.data = Data(buffer: UnsafeBufferPointer(start: &weights, count: weights.count)) // Data pointer was not containing full size
        
        let value = self.data?.withUnsafeBytes {
            $0.load(as: Float16.self)
        }
        
        return (self.data != nil)
    }
    
    func purge() {
        data = nil
    }
    
    func label() -> String? {
        return name
    }
    
    func dataType() -> MPSDataType {
        return .float32
    }
    
    func copy(with zone: NSZone? = nil) -> Any {
        fatalError("copyWithZone not implemented")
    }
    
}
