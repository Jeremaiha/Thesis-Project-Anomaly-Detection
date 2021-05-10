//
//  NetworkDataSource.swift
//  TinyYOLO-NNGraph
//
//  Created by German Shiklov on 04/09/2019.
//  Copyright © 2019 MachineThink. All rights reserved.
//

import Foundation
import MetalPerformanceShaders

class NNDataSource: NSObject, MPSCNNConvolutionDataSource {
    let name: String
    let kernelWidth: Int
    let kernelHeight: Int
    let inputFeatureChannels: Int
    let outputFeatureChannels: Int
    let useLeaky: Bool
    
    var data: Data?
    var biasVector: [Float]?
    
    init(_ name: String, _ kernelWidth: Int, _ kernelHeight: Int,
         _ inputFeatureChannels: Int, _ outputFeatureChannels: Int,
         useLeaky: Bool = true) {
        self.name = name
        self.kernelWidth = kernelWidth
        self.kernelHeight = kernelHeight
        self.inputFeatureChannels = inputFeatureChannels
        self.outputFeatureChannels = outputFeatureChannels
        self.useLeaky = useLeaky
                
        
        var values = UtilsProvider.shared.initXavierWeights_Sigmoid(inputFeatureChannels)
//        self.biasVector = [Float](repeating: 0, count: inputFeatureChannels)
        self.biasVector = values
    }
    
    func descriptor() -> MPSCNNConvolutionDescriptor {
        let desc = MPSCNNConvolutionDescriptor(kernelWidth: kernelWidth,
                                               kernelHeight: kernelHeight,
                                               inputFeatureChannels: inputFeatureChannels,
                                               outputFeatureChannels: outputFeatureChannels)
        if useLeaky {
//            desc.setNeuronType(.reLU, parameterA: 0.1, parameterB: 0)
            
            // This layer has batch normalization applied to it. The data for this
            // layer is stored as: [ weights | mean | variance | gamma | beta ].
            data?.withUnsafeBytes { (ptr: UnsafePointer<Float>) -> Void in
                let weightsSize = outputFeatureChannels * kernelHeight * kernelWidth * inputFeatureChannels
                let mean = ptr.advanced(by: weightsSize)
                let variance = mean.advanced(by: outputFeatureChannels)
                let gamma = variance.advanced(by: outputFeatureChannels)
                let beta = gamma.advanced(by: outputFeatureChannels) // acts as bias
                desc.setBatchNormalizationParametersForInferenceWithMean(mean,
                                                                         variance: variance, gamma: gamma, beta: beta, epsilon: 1e-3)
            }
        } else {
//            desc.setNeuronType(.sigmoid, parameterA: 0, parameterB: 0)
            // Notice:
            // * hardSigmoid - helps run sigmoid faster, less precision.
            // * soft sign - lower boundy asymptote.
        }
        return desc
    }
    
    func weights() -> UnsafeMutableRawPointer {
        return UnsafeMutableRawPointer(mutating: (data! as NSData).bytes)
    }
    
    func biasTerms() -> UnsafeMutablePointer<Float>? {
        guard var biasVector = self.biasVector else { return nil }
        let pointer: UnsafeMutablePointer = UnsafeMutablePointer(mutating: biasVector)
        return pointer
    }
    
    func load() -> Bool {
        let length = self.inputFeatureChannels
        
        
        var weights = UtilsProvider.shared.initXavierWeights_f16(length * length)
//        var weights = [Float](repeating: 1, count: length * length)
        
        // ------------------------------------------------------------------------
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


extension MPSCNNConvolutionDataSource {
    
    func getRandomXavierWeights(_ length: Int) {
                
        
    }
    
    
}
